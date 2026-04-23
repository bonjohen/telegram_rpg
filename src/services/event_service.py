"""Event logging service."""

from src.db import queries
from src.db.connection import get_db


def log_event(
    event_type: str, actor_id: int | None = None, detail: str = "", is_public: bool = True
) -> int:
    with get_db() as conn:
        return queries.log_event(
            conn, event_type, actor_id=actor_id, detail=detail, is_public=1 if is_public else 0
        )


def log_secret(character_id: int, event_type: str, detail: str = "") -> int:
    with get_db() as conn:
        return queries.log_secret(conn, character_id, event_type, detail)
