import re
import sys
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app import llm_client
from app.llm_client import Answer, IncompleteAnswer, OtherFailure, QuotaReached
from app.llm_client.contract import AdapterResult
from app.main import app, create_app
from app.messages import Message
from app.system_prompt import load_system_prompt

PROMPT = "test prompt"
FOLLOWUPS = ["question 1", "question 2"]
REASON = "internal provider reason"


class FakeChatStore:
    """Returns its own list, so a caller that changes it is caught."""

    def __init__(self):
        self.sessions = {}

    def get_history(self, session_id):
        return self.sessions.setdefault(session_id, [])

    def append(self, session_id, message):
        self.sessions.setdefault(session_id, []).append(message)


class FakeGenerate:
    """Records its input and answers "answer N", or raises `error` if set."""

    def __init__(self):
        self.calls = []
        self.error = None

    def __call__(self, history, system_prompt):
        self.calls.append((list(history), system_prompt))
        if self.error:
            raise self.error
        return Answer(
            answer=f"answer {len(self.calls)}", suggested_followups=FOLLOWUPS
        )


@pytest.fixture
def store():
    return FakeChatStore()


@pytest.fixture
def generate():
    return FakeGenerate()


@pytest.fixture
def client(store, generate):
    return TestClient(create_app(store, generate, PROMPT))


def send(client, message, session_id="a"):
    return client.post("/chat", json={"session_id": session_id, "message": message})


def test_returns_answer_and_followups(client):
    response = send(client, "hello")

    assert response.status_code == 200
    assert response.json() == {"answer": "answer 1", "suggested_followups": FOLLOWUPS}


def test_second_message_sends_full_history(client, generate):
    send(client, "first")
    send(client, "second")

    assert [history for history, _ in generate.calls] == [
        [Message("user", "first")],
        [
            Message("user", "first"),
            Message("assistant", "answer 1"),
            Message("user", "second"),
        ],
    ]


def test_sessions_do_not_mix(client, generate):
    send(client, "from a", session_id="a")
    send(client, "from b", session_id="b")

    assert generate.calls[1][0] == [Message("user", "from b")]


def check_error(client, generate, error, status):
    generate.error = error
    response = send(client, "hello")

    assert response.status_code == status
    assert list(response.json()) == ["error"]
    assert re.search(r"[\u05D0-\u05EA]", response.json()["error"])
    assert REASON not in response.text
    return response.json()["error"]


def test_incomplete_answer_is_502(client, generate):
    check_error(client, generate, IncompleteAnswer(REASON), 502)


def test_quota_is_429(client, generate):
    message = check_error(client, generate, QuotaReached(REASON), 429)

    assert "המכסה" in message
    assert "מאוחר יותר" in message


def test_other_failure_is_500(client, generate):
    check_error(client, generate, OtherFailure(REASON), 500)


@pytest.mark.parametrize("error_class", [QuotaReached, IncompleteAnswer, OtherFailure])
def test_failed_message_is_not_saved(client, store, generate, error_class):
    send(client, "first")
    before = list(store.sessions["a"])

    generate.error = error_class(REASON)
    send(client, "second")
    assert store.sessions["a"] == before

    generate.error = None
    send(client, "second")
    assert generate.calls[-1][0] == [*before, Message("user", "second")]


def test_prompt_file_text_reaches_generate(tmp_path, store, generate):
    path = tmp_path / "prompt.md"

    for text in ("\nold text \n", "\nnew text \n"):
        path.write_text(text, encoding="utf-8")
        send(TestClient(create_app(store, generate, load_system_prompt(path))), "hi")

    assert [prompt for _, prompt in generate.calls] == ["\nold text \n", "\nnew text \n"]


@pytest.mark.parametrize(
    "body",
    [
        {"session_id": "", "message": "hello"},
        {"session_id": "a", "message": ""},
        {"session_id": "a"},
        {"message": "hello"},
    ],
)
def test_empty_or_missing_field_is_rejected(client, generate, body):
    assert client.post("/chat", json=body).status_code == 422
    assert generate.calls == []


def test_real_app_uses_llm_client_and_prompt_file(monkeypatch):
    prompts = []

    def complete(history, system_prompt, model):
        prompts.append(system_prompt)
        answer = Answer(answer="from adapter", suggested_followups=FOLLOWUPS)
        return AdapterResult(answer, 1, 2)

    monkeypatch.setitem(sys.modules, "fake_adapter", SimpleNamespace(complete=complete))
    monkeypatch.setitem(llm_client.ADAPTERS, "fake", "fake_adapter")
    monkeypatch.setenv("LLM_PROVIDER", "fake")
    monkeypatch.setenv("LLM_MODEL", "fake-1")

    response = send(TestClient(app), "hello", session_id="wiring-test")

    assert response.json()["answer"] == "from adapter"
    assert prompts == [load_system_prompt()]
