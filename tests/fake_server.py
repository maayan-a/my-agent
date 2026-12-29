"""The real app and page with a fake model, for checking the page by hand.

Run: .venv/bin/python -m uvicorn tests.fake_server:app --port 8001
Send 429, 502 or 500 to get that error. Any other message gets an answer.
"""

from app.chat_store import ChatStore
from app.llm_client import Answer, IncompleteAnswer, OtherFailure, QuotaReached
from app.main import create_app
from app.messages import Message

ERRORS = {"429": QuotaReached, "502": IncompleteAnswer, "500": OtherFailure}


def generate(history: list[Message], system_prompt: str) -> Answer:
    message = history[-1].content
    if message in ERRORS:
        raise ERRORS[message]("fake error")
    number = sum(item.role == "user" for item in history)
    return Answer(
        answer=f"{message}\n\nהודעה מספר {number} בשיחה הזאת.",
        suggested_followups=["מה מאפיין אנרגיית אש?", "מה מאפיין אנרגיית מים?"],
    )


app = create_app(ChatStore(), generate, "fake prompt")
