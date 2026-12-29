import re
import sys
from types import ModuleType

import pytest
from pydantic import ValidationError

from app import llm_client
from app.llm_client import (
    Answer,
    IncompleteAnswer,
    LLMError,
    OtherFailure,
    QuotaReached,
)
from app.llm_client.contract import AdapterResult
from app.messages import Message

HISTORY = [Message(role="user", content="made-up card")]
PROMPT = "made-up system prompt"
ANSWER = Answer(answer="Fire", suggested_followups=["Why?", "What else?"])

LOG_LINE = re.compile(
    r"llm_call provider=(?P<provider>\S+) model=(?P<model>\S+)"
    r" duration_ms=(?P<duration_ms>\d+)"
    r" input_tokens=(?P<input_tokens>\S+) output_tokens=(?P<output_tokens>\S+)"
    r" complete=(?P<complete>yes|no) reason=(?P<reason>.+)"
)


@pytest.fixture
def use_adapter(monkeypatch):
    """Registers a fake adapter module and selects it, with model fake-1."""

    def register(complete):
        module = ModuleType("fake_llm_adapter")
        module.complete = complete
        monkeypatch.setitem(sys.modules, "fake_llm_adapter", module)
        monkeypatch.setitem(llm_client.ADAPTERS, "fake", "fake_llm_adapter")
        monkeypatch.setenv("LLM_PROVIDER", "fake")
        monkeypatch.setenv("LLM_MODEL", "fake-1")

    return register


def returns(result):
    return lambda history, system_prompt, model: result


def raises(error):
    def complete(history, system_prompt, model):
        raise error

    return complete


def read_log_line(capsys):
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 1
    match = LOG_LINE.fullmatch(lines[0])
    assert match, lines[0]
    return match.groupdict()


@pytest.mark.parametrize(
    "answer, followups",
    [
        ("Fire", ["one"]),
        ("Fire", ["one", "two", "three", "four"]),
        ("", ["one", "two"]),
    ],
)
def test_answer_requires_two_or_three_followups(answer, followups):
    with pytest.raises(ValidationError):
        Answer(answer=answer, suggested_followups=followups)


@pytest.mark.parametrize("followups", [["one", "two"], ["one", "two", "three"]])
def test_answer_accepts_two_or_three_followups(followups):
    answer = Answer(answer="Fire", suggested_followups=followups)

    assert answer.suggested_followups == followups


def test_generate_passes_history_prompt_and_model(use_adapter, monkeypatch):
    calls = []

    def complete(history, system_prompt, model):
        calls.append((history, system_prompt, model))
        return AdapterResult(answer=ANSWER, input_tokens=1, output_tokens=2)

    use_adapter(complete)
    first = llm_client.generate(HISTORY, PROMPT)
    monkeypatch.setenv("LLM_MODEL", "fake-2")
    llm_client.generate(HISTORY, PROMPT)

    assert first == ANSWER
    assert calls == [(HISTORY, PROMPT, "fake-1"), (HISTORY, PROMPT, "fake-2")]


def test_success_prints_one_log_line(use_adapter, capsys):
    use_adapter(returns(AdapterResult(ANSWER, input_tokens=12, output_tokens=34)))

    llm_client.generate(HISTORY, PROMPT)

    fields = read_log_line(capsys)
    fields.pop("duration_ms")
    assert fields == {
        "provider": "fake",
        "model": "fake-1",
        "input_tokens": "12",
        "output_tokens": "34",
        "complete": "yes",
        "reason": "-",
    }


@pytest.mark.parametrize("error_class", [QuotaReached, IncompleteAnswer, OtherFailure])
def test_each_failure_prints_one_log_line(use_adapter, capsys, error_class):
    error = error_class("HTTP 404", input_tokens=5, output_tokens=6)
    use_adapter(raises(error))

    with pytest.raises(LLMError) as caught:
        llm_client.generate(HISTORY, PROMPT)

    assert caught.value is error
    fields = read_log_line(capsys)
    fields.pop("duration_ms")
    assert fields == {
        "provider": "fake",
        "model": "fake-1",
        "input_tokens": "5",
        "output_tokens": "6",
        "complete": "no",
        "reason": "HTTP 404",
    }


@pytest.mark.parametrize("succeeds", [True, False])
def test_missing_tokens_are_unknown(use_adapter, capsys, succeeds):
    if succeeds:
        use_adapter(returns(AdapterResult(ANSWER, None, None)))
        llm_client.generate(HISTORY, PROMPT)
    else:
        use_adapter(raises(QuotaReached("HTTP 429")))
        with pytest.raises(QuotaReached):
            llm_client.generate(HISTORY, PROMPT)

    fields = read_log_line(capsys)
    assert fields["input_tokens"] == "unknown"
    assert fields["output_tokens"] == "unknown"


def test_unexpected_exception_becomes_other_failure(use_adapter, capsys):
    use_adapter(raises(KeyError("private provider text")))

    with pytest.raises(OtherFailure) as caught:
        llm_client.generate(HISTORY, PROMPT)

    # The provider's exception must not travel out attached to ours.
    assert caught.value.__cause__ is None
    assert caught.value.__context__ is None
    assert caught.value.reason == "KeyError"
    fields = read_log_line(capsys)
    assert fields["complete"] == "no"
    assert fields["reason"] == "KeyError"


@pytest.mark.parametrize(
    "variable, value, reason",
    [
        ("LLM_PROVIDER", None, "LLM_PROVIDER is missing"),
        ("LLM_PROVIDER", "nobody", "LLM_PROVIDER is not recognized"),
        ("LLM_MODEL", None, "LLM_MODEL is missing"),
    ],
)
def test_missing_or_unknown_provider_is_other_failure(
    use_adapter, monkeypatch, capsys, variable, value, reason
):
    use_adapter(returns(AdapterResult(ANSWER, 1, 2)))
    if value is None:
        monkeypatch.delenv(variable)
    else:
        monkeypatch.setenv(variable, value)

    with pytest.raises(OtherFailure) as caught:
        llm_client.generate(HISTORY, PROMPT)

    assert caught.value.reason == reason
    fields = read_log_line(capsys)
    assert fields["complete"] == "no"
    assert fields["reason"] == reason
    logged = fields["provider" if variable == "LLM_PROVIDER" else "model"]
    assert logged == (value or "unknown")
