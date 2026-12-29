"""The only way to the model. Provider details stay inside the adapters."""

import os
import time
from importlib import import_module

from app.llm_client.contract import (
    AdapterResult,
    Answer,
    IncompleteAnswer,
    LLMError,
    OtherFailure,
    QuotaReached,
)
from app.messages import Message

__all__ = [
    "Answer",
    "IncompleteAnswer",
    "LLMError",
    "OtherFailure",
    "QuotaReached",
    "generate",
]

# Provider name to the module that has its complete() function.
ADAPTERS: dict[str, str] = {
    "gemini": "app.llm_client.gemini_adapter",
}


def generate(history: list[Message], system_prompt: str) -> Answer:
    """Returns the model's answer, or raises one of the LLMError subclasses."""
    provider = os.environ.get("LLM_PROVIDER")
    model = os.environ.get("LLM_MODEL")
    input_tokens = output_tokens = None
    complete = "no"
    reason = "interrupted"
    start = time.perf_counter()
    try:
        result = _call_adapter(provider, model, history, system_prompt)
        input_tokens = result.input_tokens
        output_tokens = result.output_tokens
        complete = "yes"
        reason = "-"
        return result.answer
    except LLMError as error:
        input_tokens = error.input_tokens
        output_tokens = error.output_tokens
        reason = error.reason
        raise
    finally:
        duration_ms = round((time.perf_counter() - start) * 1000)
        print(
            f"llm_call provider={provider or 'unknown'} model={model or 'unknown'}"
            f" duration_ms={duration_ms}"
            f" input_tokens={_or_unknown(input_tokens)}"
            f" output_tokens={_or_unknown(output_tokens)}"
            f" complete={complete} reason={reason}",
            flush=True,
        )


def _call_adapter(
    provider: str | None,
    model: str | None,
    history: list[Message],
    system_prompt: str,
) -> AdapterResult:
    if not provider:
        raise OtherFailure("LLM_PROVIDER is missing")
    if provider not in ADAPTERS:
        raise OtherFailure("LLM_PROVIDER is not recognized")
    if not model:
        raise OtherFailure("LLM_MODEL is missing")
    try:
        adapter = import_module(ADAPTERS[provider])
        return adapter.complete(history, system_prompt, model)
    except LLMError:
        raise
    except Exception as error:
        failure = OtherFailure(type(error).__name__)
    # Raised outside the except block, so the provider's error isn't attached.
    raise failure


def _or_unknown(tokens: int | None) -> int | str:
    return "unknown" if tokens is None else tokens
