"""Recap service — generate chronological summary from event log."""

from src.db import queries
from src.db.connection import get_db


def generate_recap(limit: int = 20) -> str:
    """Generate a recap from recent public events."""
    with get_db() as conn:
        events = queries.get_recent_events(conn, limit=limit, public_only=True)

    if not events:
        return "Nothing noteworthy has happened recently."

    # Events come newest-first, reverse for chronological order
    events.reverse()

    lines = ["📜 *Recent Events:*", ""]
    for event in events:
        detail = event["detail"]
        icon = _event_icon(event["event_type"])
        lines.append(f"{icon} {detail}")

    return "\n".join(lines)


def _event_icon(event_type: str) -> str:
    icons = {
        "join": "🚪",
        "buy": "🛒",
        "rest": "🛏️",
        "rumor": "👂",
        "npc_talk": "🗣️",
        "skill_check": "🎲",
        "spell_cast": "✨",
        "encounter_start": "⚔️",
        "encounter_action": "⚔️",
        "encounter_end": "🏳️",
    }
    return icons.get(event_type, "•")
