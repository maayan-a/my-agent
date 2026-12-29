from app.chat_store import ChatStore
from app.messages import Message


def test_history_keeps_order():
    store = ChatStore()
    first = Message(role="user", content="first")
    second = Message(role="assistant", content="second")

    store.append("a", first)
    store.append("a", second)

    assert store.get_history("a") == [first, second]


def test_sessions_are_separate():
    store = ChatStore()
    message = Message(role="user", content="only in a")

    store.append("a", message)

    assert store.get_history("a") == [message]
    assert store.get_history("b") == []


def test_returned_history_is_a_copy():
    store = ChatStore()
    message = Message(role="user", content="kept")
    store.append("a", message)

    store.get_history("a").clear()
    store.get_history("new").append(message)

    assert store.get_history("a") == [message]
    assert store.get_history("new") == []
