import json

import httpx2
import pytest
from google.genai import errors, types

from app import llm_client
from app.llm_client import (
    Answer,
    IncompleteAnswer,
    LLMError,
    OtherFailure,
    QuotaReached,
    gemini_adapter,
)
from app.messages import Message

HISTORY = [
    Message(role="user", content="made-up card"),
    Message(role="assistant", content="Fire"),
    Message(role="user", content="Why?"),
]
PROMPT = "made-up system prompt"
REPLY = {"answer": "Fire", "suggested_followups": ["Why?", "What else?"]}
PRIVATE = "private provider text"


class FakeSDK:
    """Stands in for genai.Client. Keeps the arguments, gives a set outcome."""

    def __init__(self):
        self.outcome = reply_with(json.dumps(REPLY))
        self.client_args = []
        self.calls = []
        self.models = self
        self.closed = False

    def Client(self, **kwargs):
        self.client_args.append(kwargs)
        return self

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.closed = True

    def generate_content(self, **kwargs):
        self.calls.append(kwargs)
        if isinstance(self.outcome, Exception):
            raise self.outcome
        return self.outcome


def reply_with(text, finish_reason="STOP"):
    return types.GenerateContentResponse(
        candidates=[
            types.Candidate(
                content=types.Content(
                    role="model", parts=[types.Part.from_text(text=text)]
                ),
                finish_reason=finish_reason,
            )
        ],
        usage_metadata=types.GenerateContentResponseUsageMetadata(
            prompt_token_count=10, candidates_token_count=20, thoughts_token_count=5
        ),
    )


def http_error(code):
    return errors.APIError(code, {"error": {"message": PRIVATE, "status": "X"}})


@pytest.fixture
def sdk(monkeypatch):
    fake = FakeSDK()
    monkeypatch.setattr(gemini_adapter.genai, "Client", fake.Client)
    monkeypatch.setenv("GEMINI_API_KEY", "fake-key")
    return fake


def complete():
    return gemini_adapter.complete(HISTORY, PROMPT, "fake-1")


def fails_with(error_class):
    """Runs complete() and returns its error, checked to carry no SDK details."""
    with pytest.raises(LLMError) as caught:
        complete()
    error = caught.value
    assert type(error) is error_class
    # The provider's exception must not travel out attached to ours.
    assert error.__cause__ is None
    assert error.__context__ is None
    assert PRIVATE not in error.reason
    assert "\n" not in error.reason
    return error


def test_maps_roles_and_system_prompt(sdk):
    complete()

    [call] = sdk.calls
    sent = [(item.role, [part.text for part in item.parts]) for item in call["contents"]]
    assert sent == [
        ("user", ["made-up card"]),
        ("model", ["Fire"]),
        ("user", ["Why?"]),
    ]
    assert call["config"].system_instruction == PROMPT


def test_requests_json_with_answer_schema(sdk):
    complete()

    config = sdk.calls[0]["config"]
    assert config.response_mime_type == "application/json"
    assert config.response_json_schema == Answer.model_json_schema()


def test_client_gets_key_and_timeout_and_is_closed(sdk, monkeypatch):
    # The SDK prefers GOOGLE_API_KEY, so ours has to be passed explicitly.
    monkeypatch.setenv("GOOGLE_API_KEY", "another-fake-key")

    complete()

    [args] = sdk.client_args
    key_is_ours = args["api_key"] == "fake-key"
    assert key_is_ours
    assert args["http_options"].timeout == 60_000
    assert sdk.closed


def test_model_comes_from_env(sdk, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    for model in ("fake-1", "fake-2"):
        monkeypatch.setenv("LLM_MODEL", model)
        llm_client.generate(HISTORY, PROMPT)

    assert [call["model"] for call in sdk.calls] == ["fake-1", "fake-2"]


def test_returns_answer_and_tokens(sdk):
    result = complete()

    assert result.answer == Answer(**REPLY)
    assert result.input_tokens == 10
    assert result.output_tokens == 25


def test_tokens_without_thoughts(sdk):
    sdk.outcome.usage_metadata.thoughts_token_count = None

    assert complete().output_tokens == 20


def test_missing_usage_gives_unknown_tokens(sdk):
    sdk.outcome.usage_metadata = None

    result = complete()

    assert result.input_tokens is None
    assert result.output_tokens is None


def test_429_is_quota_reached(sdk):
    sdk.outcome = http_error(429)

    assert fails_with(QuotaReached).reason == "HTTP 429"


def test_max_tokens_is_incomplete_and_keeps_tokens(sdk):
    sdk.outcome = reply_with('{"answer": "Fi', finish_reason="MAX_TOKENS")

    error = fails_with(IncompleteAnswer)

    assert error.reason == "MAX_TOKENS"
    assert error.input_tokens == 10
    assert error.output_tokens == 25


def test_missing_finish_reason_is_incomplete(sdk):
    sdk.outcome = reply_with(json.dumps(REPLY), finish_reason=None)

    assert fails_with(IncompleteAnswer).reason == "no finish reason"


def test_blocked_prompt_is_incomplete(sdk):
    sdk.outcome = types.GenerateContentResponse(
        candidates=None,
        prompt_feedback=types.GenerateContentResponsePromptFeedback(
            block_reason="SAFETY", block_reason_message=PRIVATE
        ),
        usage_metadata=types.GenerateContentResponseUsageMetadata(
            prompt_token_count=10
        ),
    )

    error = fails_with(IncompleteAnswer)

    assert error.reason == "blocked SAFETY"
    assert error.input_tokens == 10
    assert error.output_tokens is None


def test_no_candidates_and_no_block_reason_is_incomplete(sdk):
    sdk.outcome = types.GenerateContentResponse(candidates=None)

    assert fails_with(IncompleteAnswer).reason == "no candidates"


@pytest.mark.parametrize("code", [404, 503])
def test_other_http_error_is_other_failure(sdk, code):
    sdk.outcome = http_error(code)

    assert fails_with(OtherFailure).reason == f"HTTP {code}"


def test_network_error_is_other_failure(sdk):
    sdk.outcome = httpx2.ConnectError(PRIVATE)

    assert fails_with(OtherFailure).reason == "ConnectError"


@pytest.mark.parametrize(
    "text",
    [
        "{" + PRIVATE,
        json.dumps({"answer": PRIVATE, "suggested_followups": ["one"]}),
        "",
    ],
    ids=["broken JSON", "one follow-up", "empty"],
)
def test_reply_not_matching_schema_is_other_failure(sdk, text):
    sdk.outcome = reply_with(text)

    error = fails_with(OtherFailure)

    assert error.reason == "answer does not match the schema"
    assert error.input_tokens == 10
    assert error.output_tokens == 25


def test_missing_api_key_is_other_failure(sdk, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY")

    assert fails_with(OtherFailure).reason == "GEMINI_API_KEY is missing"
    assert sdk.client_args == []
