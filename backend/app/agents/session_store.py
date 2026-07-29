from __future__ import annotations

from threading import Lock

from app.agents.models import AgentState


class AgentSessionStore:
    def __init__(self) -> None:
        self._items: dict[str, AgentState] = {}
        self._lock = Lock()

    def create(self, state: AgentState) -> AgentState:
        with self._lock:
            self._items[state.sessionId] = state
        return state

    def get(self, session_id: str) -> AgentState | None:
        with self._lock:
            return self._items.get(session_id)

    def save(self, state: AgentState) -> None:
        state.touch()
        with self._lock:
            self._items[state.sessionId] = state

    def reset(self, session_id: str) -> AgentState | None:
        with self._lock:
            old = self._items.get(session_id)
            if not old:
                return None
            new_state = AgentState(sessionId=session_id, studentId=old.studentId, task=old.task)
            self._items[session_id] = new_state
            return new_state


agent_session_store = AgentSessionStore()
