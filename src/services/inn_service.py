"""Inn state and NPC presence service."""

import json
import random
from pathlib import Path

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


def trigger_random_event() -> dict | None:
    """Trigger a random inn event. Returns event info or None if no event triggered."""
    events_path = Path(__file__).parent.parent.parent / "seeds" / "events.json"
    with open(events_path) as f:
        events = json.load(f)

    event = random.choice(events)

    with get_db() as conn:
        queries.update_inn_state(conn, active_event=event["name"])
        queries.log_event(conn, "inn_event", detail=event["description"], is_public=1)

    return {
        "name": event["name"],
        "description": event["description"],
        "type": event["type"],
        "effects": event.get("effects", []),
    }
