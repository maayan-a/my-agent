import re

import pytest
from fastapi.testclient import TestClient

from app.chat_store import ChatStore
from app.main import create_app


def fail_if_called(history, system_prompt):
    raise AssertionError("the page must not call the model")


@pytest.fixture
def page():
    client = TestClient(create_app(ChatStore(), fail_if_called, "test prompt"))
    return client.get("/")


@pytest.fixture
def send():
    # Imported here, so that a missing fake server doesn't fail the page tests.
    from tests.fake_server import app

    client = TestClient(app)

    def send(message, session_id):
        body = {"session_id": session_id, "message": message}
        return client.post("/chat", json=body)

    return send


def test_root_serves_page(page):
    assert page.status_code == 200
    assert page.headers["content-type"].startswith("text/html")
    html_tag = re.search(r"<html[^>]*>", page.text).group()
    assert 'lang="he"' in html_tag
    assert 'dir="rtl"' in html_tag


@pytest.mark.parametrize("name", ["innerHTML", "outerHTML", "insertAdjacentHTML"])
def test_page_never_renders_html_from_text(page, name):
    assert page.status_code == 200
    assert name not in page.text


def test_page_loads_nothing_external(page):
    assert page.status_code == 200
    assert not re.search(r"https?://|\bsrc=|\bhref=|@import|url\(", page.text)


@pytest.mark.parametrize("status", [429, 502, 500])
def test_fake_server_errors(send, status):
    response = send(str(status), f"error-{status}")

    assert response.status_code == status
    assert list(response.json()) == ["error"]


def test_fake_server_repeats_message_and_counts_per_session(send):
    def number(message, session_id):
        answer = send(message, session_id).json()["answer"]
        assert answer.startswith(message)
        return re.search(r"הודעה מספר (\d+)", answer).group(1)

    assert number("line 1\nline 2", "tab-1") == "1"
    assert number("next", "tab-1") == "2"
    assert number("other", "tab-2") == "1"
