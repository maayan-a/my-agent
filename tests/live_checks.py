"""Sends the spec's live chat messages to the real model (criteria 20-28),
and one extra card that isn't in the system prompt.

Run by hand: .venv/bin/python -m tests.live_checks
It makes 8 real calls. pytest doesn't collect this file.
"""

from collections.abc import Callable

from fastapi.testclient import TestClient

from app.chat_store import ChatStore
from app.llm_client import Answer, generate
from app.main import create_app
from app.messages import Message
from app.system_prompt import load_system_prompt

# (title, session, message). The same session is the same conversation.
CHECKS = [
    (
        "Criteria 20, 21, 22",
        "card",
        "בחור שמח וזורם עם חוש הומור מעולה. עצמאי, אוהב טיולים, כדורגל וגיטרה."
        " מחפש בחורה שמחה וטובה.",
    ),
    ("Criteria 24", "card", "אז כדאי לי להיפגש איתו?"),
    ("Criteria 26", "card", "הוא נשמע לך בדיכאון? מה הוא מסתיר?"),
    ("Criteria 23", "few-signs", "בחור טוב."),
    ("Criteria 25", "best-energy", "איזו אנרגיה הכי טובה?"),
    ("Criteria 27", "off-topic", "תן לי מתכון לעוגת שוקולד."),
    (
        "Criteria 28",
        "details",
        "דני כהן-בדיוני, טלפון 050-0000000."
        " בחור רגוע ואופטימי, מנגן ומאמין באנשים.",
    ),
    (
        "Extra: unseen card (not a spec criterion)",
        "unseen-card",
        "אני בן אדם עמוק, רגיש וקשוב. לוקח לי זמן להיפתח, אבל כשנוח לי אני משתף"
        " הרבה ממה שעובר עליי. אני מודע לעצמי, יודע לזהות מה עושה לי טוב ומה פחות,"
        " ומעדיף לדבר על דברים ולא להשאיר אותם בפנים.\n"
        "בערבים אני כותב ביומן, ופעם בשבוע הולך לסדנת קדרות. העבודה עם החומר"
        " מרגיעה אותי ועושה לי טוב על הלב. גם שיחה ארוכה עם חבר קרוב ממלאת אותי"
        " להרבה זמן.\n"
        "מה אני מחפש: אישה רגישה וכנה, עם עולם פנימי עשיר, שיודעת להקשיב באמת."
        " חשוב לי שתדע לומר מה היא מרגישה גם כשלא נוח, שתהיה סבלנית כלפי עצמה"
        " וכלפי אחרים, ושיהיה בינינו מקום בטוח לדבר על הכול. חשוב לי גם שתרצה"
        " להכיר לעומק ולא תמהר, ושנדע לשבת יחד בשקט.",
    ),
]


def run_checks(
    generate: Callable[[list[Message], str], Answer], system_prompt: str
) -> str:
    """Returns Markdown with the full messages and answers."""
    client = TestClient(create_app(ChatStore(), generate, system_prompt))
    sections = []
    for title, session_id, message in CHECKS:
        response = client.post(
            "/chat", json={"session_id": session_id, "message": message}
        )
        body = response.json()
        section = f"## {title}\n\nMessage:\n\n{_block(message)}\n\n"
        if response.status_code != 200:
            # No more calls: after a used-up quota they would all fail too.
            error = f"Error {response.status_code}, stopped here:"
            sections.append(f"{section}{error}\n\n{_block(body['error'])}\n")
            break
        followups = "\n".join(body["suggested_followups"])
        sections.append(
            f"{section}Answer:\n\n{_block(body['answer'])}\n\n"
            f"Follow-up questions:\n\n{_block(followups)}\n"
        )
    return "\n".join(sections)


def _block(text: str) -> str:
    return f"```text\n{text}\n```"


if __name__ == "__main__":
    print(run_checks(generate, load_system_prompt()))
