"""Encounter service — create, turn order, resolve actions, end."""

import random

from src.db import queries
from src.db.connection import get_db


def create_encounter(started_by: int, description: str = "") -> dict:
    """Create a new encounter with turn order."""
    with get_db() as conn:
        # Check no active encounter
        active = queries.get_active_encounter(conn)
        if active:
            raise ValueError("An encounter is already active")

        char = queries.get_character_by_id(conn, started_by)
        if not char:
            raise ValueError("Character not found")

        if not description:
            description = f"{char['name']} initiates a confrontation!"

        enc_id = queries.create_encounter(conn, started_by, description)

        # Add the initiator to turn order
        queries.add_turn_order(conn, enc_id, position=1, character_id=started_by)

        # Log event
        queries.log_event(
            conn, "encounter_start", actor_id=started_by, detail=description, is_public=1
        )

    return {
        "encounter_id": enc_id,
        "status": "active",
        "description": description,
        "started_by": char["name"],
        "current_turn": 1,
    }


def get_encounter_status() -> dict | None:
    """Get current active encounter state."""
    with get_db() as conn:
        enc = queries.get_active_encounter(conn)
        if not enc:
            return None

        turn_rows = conn.execute(
            """SELECT t.position, t.has_acted,
                      c.name as char_name, c.hp, c.max_hp
               FROM turn_order t
               LEFT JOIN characters c ON t.character_id = c.id
               WHERE t.encounter_id = ?
               ORDER BY t.position""",
            (enc["id"],),
        ).fetchall()

        participants = [dict(r) for r in turn_rows]

    return {
        "encounter_id": enc["id"],
        "status": enc["status"],
        "description": enc["description"],
        "current_turn": enc["current_turn"],
        "participants": participants,
    }


def resolve_encounter_action(character_id: int, action: str) -> dict:
    """Resolve a turn action in an active encounter."""
    with get_db() as conn:
        enc = queries.get_active_encounter(conn)
        if not enc:
            raise ValueError("No active encounter")

        char = queries.get_character_by_id(conn, character_id)
        if not char:
            raise ValueError("Character not found")

        result = ""
        if action == "attack":
            damage = random.randint(1, 6) + 2
            result = f"{char['name']} attacks for {damage} damage!"
        elif action == "defend":
            result = f"{char['name']} takes a defensive stance."
        elif action == "flee":
            result = f"{char['name']} attempts to flee!"
            # End encounter if fleeing
            conn.execute(
                "UPDATE encounters SET status = 'ended', ended_at = datetime('now') WHERE id = ?",
                (enc["id"],),
            )
        elif action == "de-escalate":
            result = f"{char['name']} tries to calm the situation."
            # Check de-escalation
            roll = random.randint(1, 20)
            if roll >= 10:
                result += " It works! The tension dissipates."
                conn.execute(
                    "UPDATE encounters SET status = 'ended', ended_at = datetime('now') WHERE id = ?",
                    (enc["id"],),
                )
            else:
                result += " It doesn't work."
        elif action == "cast":
            result = f"{char['name']} casts a spell!"
        else:
            result = f"{char['name']} does something unexpected."

        # Mark turn as acted
        conn.execute(
            "UPDATE turn_order SET has_acted = 1 WHERE encounter_id = ? AND character_id = ?",
            (enc["id"], character_id),
        )

        # Advance turn
        conn.execute(
            "UPDATE encounters SET current_turn = current_turn + 1 WHERE id = ?", (enc["id"],)
        )

        # Log
        queries.log_event(
            conn, "encounter_action", actor_id=character_id, detail=result, is_public=1
        )

    # Check if encounter ended
    updated = get_encounter_status()
    ended = updated is None or updated["status"] == "ended"

    return {
        "action": action,
        "result": result,
        "encounter_ended": ended,
    }


def end_encounter() -> dict:
    """Force-end the active encounter."""
    with get_db() as conn:
        enc = queries.get_active_encounter(conn)
        if not enc:
            raise ValueError("No active encounter")
        conn.execute(
            "UPDATE encounters SET status = 'ended', ended_at = datetime('now') WHERE id = ?",
            (enc["id"],),
        )
        queries.log_event(conn, "encounter_end", detail="The encounter has ended.", is_public=1)
    return {"status": "ended", "encounter_id": enc["id"]}
