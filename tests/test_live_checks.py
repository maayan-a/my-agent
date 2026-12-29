import re

from app.llm_client import Answer, QuotaReached
from app.messages import Message
from tests.live_checks import run_checks

PROMPT = "test prompt"


class FakeGenerate:
    """Records its input and answers "answer N", or raises on call `fail_on`."""

    def __init__(self, fail_on=None):
        self.calls = []
        self.fail_on = fail_on

    def __call__(self, history, system_prompt):
        self.calls.append((list(history), system_prompt))
        number = len(self.calls)
        if number == self.fail_on:
            raise QuotaReached("HTTP 429")
        return Answer(
            answer=f"answer {number}",
            suggested_followups=[f"followup {number}a", f"followup {number}b"],
        )


def test_run_checks_covers_all_live_criteria():
    generate = FakeGenerate()

    output = run_checks(generate, PROMPT)

    assert len(generate.calls) == 8
    assert {prompt for _, prompt in generate.calls} == {PROMPT}

    headings = " ".join(re.findall(r"^## .*", output, re.MULTILINE))
    assert sorted(re.findall(r"\d+", headings)) == [str(n) for n in range(20, 29)]
    assert headings.endswith("## Extra: unseen card (not a spec criterion)")

    # 24 and 26 continue the conversation of 20, and the rest start a new one.
    histories = [history for history, _ in generate.calls]
    card = histories[0]
    after_card = [h for h in histories[1:] if h[0] == card[0]]
    assert len(card) == 1
    assert [len(h) for h in after_card] == [3, 5]
    assert after_card[0][:2] == [*card, Message("assistant", "answer 1")]
    assert after_card[1][:3] == after_card[0]
    assert "להיפגש" in after_card[0][-1].content
    assert "מסתיר" in after_card[1][-1].content
    assert [len(h) for h in histories if h[0] != card[0]] == [1, 1, 1, 1, 1]

    # The full messages, answers and follow-up questions are the evidence.
    for number, history in enumerate(histories, start=1):
        assert history[-1].content in output
        for text in (f"answer {number}", f"followup {number}a", f"followup {number}b"):
            assert text in output


def test_run_checks_stops_after_an_error():
    generate = FakeGenerate(fail_on=2)

    output = run_checks(generate, PROMPT)

    assert len(generate.calls) == 2
    assert "answer 1" in output
    assert "429" in output
