"""Private secret delivery service."""

from src.db import queries
from src.db.connection import get_db


def deliver_secret(character_id: int, event_type: str, detail: str) -> int:
    """Record a private secret event for later DM delivery."""
    with get_db() as conn:
        return queries.log_secret(conn, character_id, event_type, detail)


def get_undelivered_secrets(character_id: int) -> list[dict]:
    """Get secrets that haven't been delivered yet."""
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM secret_events WHERE character_id = ? AND delivered = 0 ORDER BY id",
            (character_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def mark_delivered(secret_id: int) -> None:
    """Mark a secret as delivered."""
    with get_db() as conn:
        conn.execute("UPDATE secret_events SET delivered = 1 WHERE id = ?", (secret_id,))
