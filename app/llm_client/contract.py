from dataclasses import dataclass

from pydantic import BaseModel, Field


class Answer(BaseModel):
    answer: str = Field(min_length=1)
    suggested_followups: list[str] = Field(min_length=2, max_length=3)


class LLMError(Exception):
    def __init__(
        self,
        reason: str,
        input_tokens: int | None = None,
        output_tokens: int | None = None,
    ) -> None:
        super().__init__(reason)
        self.reason = reason
        self.input_tokens = input_tokens
        self.output_tokens = output_tokens


class QuotaReached(LLMError):
    """The provider's quota is used up."""


class IncompleteAnswer(LLMError):
    """The model stopped before finishing its answer."""


class OtherFailure(LLMError):
    """Any other reason for not getting a valid answer."""


@dataclass
class AdapterResult:
    answer: Answer
    input_tokens: int | None
    output_tokens: int | None
