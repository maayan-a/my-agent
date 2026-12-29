"""The web server: the page at / and POST /chat."""

from collections.abc import Callable
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field

from app import llm_client
from app.chat_store import ChatStore
from app.llm_client import Answer, IncompleteAnswer, OtherFailure, QuotaReached
from app.messages import Message
from app.system_prompt import load_system_prompt

PAGE_PATH = Path(__file__).parent / "static" / "index.html"

# Error type to the status and the message that the user sees.
ERRORS: dict[type[Exception], tuple[int, str]] = {
    QuotaReached: (429, "המכסה נגמרה. כדאי לנסות שוב מאוחר יותר."),
    IncompleteAnswer: (502, "התשובה נקטעה באמצע. נסי לשלוח את ההודעה שוב."),
    OtherFailure: (500, "משהו השתבש ולא התקבלה תשובה. נסי שוב בעוד כמה דקות."),
}


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1)
    message: str = Field(min_length=1)


def create_app(
    store: ChatStore,
    generate: Callable[[list[Message], str], Answer],
    system_prompt: str,
) -> FastAPI:
    app = FastAPI()

    @app.get("/")
    def page() -> FileResponse:
        return FileResponse(PAGE_PATH)

    # Not async: the model call blocks, so FastAPI runs this in a thread.
    @app.post("/chat", response_model=Answer)
    def chat(request: ChatRequest) -> Answer | JSONResponse:
        user_message = Message("user", request.message)
        history = [*store.get_history(request.session_id), user_message]
        try:
            answer = generate(history, system_prompt)
        except tuple(ERRORS) as error:
            status, text = ERRORS[type(error)]
            return JSONResponse({"error": text}, status_code=status)
        # Saved only after success, so a failed message can be sent again.
        store.append(request.session_id, user_message)
        store.append(request.session_id, Message("assistant", answer.answer))
        return answer

    return app


app = create_app(ChatStore(), llm_client.generate, load_system_prompt())
