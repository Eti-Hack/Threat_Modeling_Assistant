import asyncio
from datetime import datetime, timezone, timedelta
from typing import Optional

from app.models.session import Session
from app.config import settings

_sessions: dict[str, Session] = {}


def get_session(session_id: str) -> Optional[Session]:
    return _sessions.get(session_id)


def save_session(session: Session) -> None:
    _sessions[session.session_id] = session


def delete_session(session_id: str) -> bool:
    if session_id in _sessions:
        del _sessions[session_id]
        return True
    return False


async def cleanup_loop() -> None:
    """Delete expired sessions every 5 minutes."""
    while True:
        await asyncio.sleep(300)
        cutoff = datetime.now(timezone.utc) - timedelta(seconds=settings.session_ttl_seconds)
        expired = [sid for sid, s in list(_sessions.items()) if s.created_at < cutoff]
        for sid in expired:
            _sessions.pop(sid, None)
