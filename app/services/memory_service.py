from collections import defaultdict, deque


_sessions: dict[str, deque[dict]] = defaultdict(lambda: deque(maxlen=10))


def add_message(session_id: str, role: str, content: str) -> None:
    _sessions[session_id].append({"role": role, "content": content})


def get_history(session_id: str) -> list[dict]:
    return list(_sessions[session_id])


def clear_history(session_id: str) -> None:
    _sessions[session_id].clear()
