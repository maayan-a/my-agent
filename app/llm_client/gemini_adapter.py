"""The Gemini adapter. The only file that knows Gemini's names."""

import os

from google import genai
from google.genai import errors, types
from pydantic import ValidationError

from app.llm_client.contract import (
    AdapterResult,
    Answer,
    IncompleteAnswer,
    LLMError,
    OtherFailure,
    QuotaReached,
)
from app.messages import Message

ROLES = {"user": "user", "assistant": "model"}
TIMEOUT_MS = 60_000


def complete(history: list[Message], system_prompt: str, model: str) -> AdapterResult:
    response = _request(history, system_prompt, model)
    input_tokens, output_tokens = _tokens(response)

    problem = _why_incomplete(response)
    if problem:
        raise IncompleteAnswer(problem, input_tokens, output_tokens)

    # response.parsed isn't used, because it stays None when the reply is invalid.
    answer = _parse(response.text or "")
    if answer is None:
        raise OtherFailure(
            "answer does not match the schema", input_tokens, output_tokens
        )
    return AdapterResult(answer, input_tokens, output_tokens)


def _request(
    history: list[Message], system_prompt: str, model: str
) -> types.GenerateContentResponse:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise OtherFailure("GEMINI_API_KEY is missing")
    failure: LLMError
    try:
        with genai.Client(
            api_key=api_key, http_options=types.HttpOptions(timeout=TIMEOUT_MS)
        ) as client:
            return client.models.generate_content(
                model=model,
                contents=[
                    types.Content(
                        role=ROLES[message.role],
                        parts=[types.Part.from_text(text=message.content)],
                    )
                    for message in history
                ],
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    response_mime_type="application/json",
                    response_json_schema=Answer.model_json_schema(),
                ),
            )
    except errors.APIError as error:
        error_class = QuotaReached if error.code == 429 else OtherFailure
        failure = error_class(f"HTTP {error.code}")
    except Exception as error:
        failure = OtherFailure(type(error).__name__)
    # Raised outside the except block, so the SDK's error isn't attached.
    raise failure


def _why_incomplete(response: types.GenerateContentResponse) -> str | None:
    """A short reason, or None when the model finished its answer."""
    if not response.candidates:
        feedback = response.prompt_feedback
        if feedback and feedback.block_reason:
            return f"blocked {feedback.block_reason.value}"
        return "no candidates"
    finish_reason = response.candidates[0].finish_reason
    if finish_reason is None:
        return "no finish reason"
    if finish_reason != types.FinishReason.STOP:
        return finish_reason.value
    return None


def _parse(text: str) -> Answer | None:
    try:
        return Answer.model_validate_json(text)
    except ValidationError:
        return None


def _tokens(
    response: types.GenerateContentResponse,
) -> tuple[int | None, int | None]:
    usage = response.usage_metadata
    if usage is None:
        return None, None
    # Thinking is billed as output, but is reported separately.
    parts = [usage.candidates_token_count, usage.thoughts_token_count]
    known = [count for count in parts if count is not None]
    return usage.prompt_token_count, sum(known) if known else None
