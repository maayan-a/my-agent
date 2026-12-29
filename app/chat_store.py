from app.messages import Message


class ChatStore:
    """Keeps each session's messages in memory, until the server stops."""

    def __init__(self) -> None:
        self._sessions: dict[str, list[Message]] = {}

    def get_history(self, session_id: str) -> list[Message]:
        return list(self._sessions.get(session_id, []))

    def append(self, session_id: str, message: Message) -> None:
        self._sessions.setdefault(session_id, []).append(message)
