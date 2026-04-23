"""Inn state and NPC presence service."""

from src.db import queries
from src.db.connection import get_db


def get_inn_state() -> dict | None:
    with get_db() as conn:
        return queries.get_inn_state(conn)


def get_npcs_present() -> list[dict]:
    with get_db() as conn:
        return queries.get_all_npcs(conn, present_only=True)


def format_inn_description(inn: dict, npcs: list[dict]) -> str:
    """Format the inn state for /look output."""
    lines = []
    lines.append("🏠 *The Hearthstone Inn*")
    lines.append("")
    lines.append(
        f"Time: {inn['time_of_day'].capitalize()} | Crowd: {inn['crowd_level']} | Noise: {inn['noise_level']}"
    )

    if inn.get("active_event"):
        lines.append(f"⚡ _{inn['active_event']}_")

    lines.append(f"Rooms available: {inn['rooms_available']}")
    lines.append("")

    if npcs:
        lines.append("*Who's here:*")
        for npc in npcs:
            lines.append(f"• *{npc['name']}* ({npc['role']}) — {npc['description'][:80]}...")
    else:
        lines.append("_The inn is strangely empty._")

    return "\n".join(lines)
