"""Skill check resolution service — d20 + modifier vs DC."""

import random

from src.db import queries
from src.db.connection import get_db


def resolve_check(character_id: int, skill_name: str, dc: int = 10) -> dict:
    """Resolve a skill check. Returns roll, modifier, total, success, and narration."""
    with get_db() as conn:
        char = queries.get_character_by_id(conn, character_id)
        if not char:
            raise ValueError("Character not found")

        # Find skill
        skills = queries.get_character_skills(conn, char["id"])
        skill = next((s for s in skills if s["name"].lower() == skill_name.lower()), None)
        if not skill:
            raise ValueError(f"Skill '{skill_name}' not found")

        modifier = skill["modifier"] + skill["base_modifier"]
        roll = random.randint(1, 20)
        total = roll + modifier
        success = total >= dc

        # Determine if natural 1 or 20
        crit = ""
        if roll == 20:
            crit = "critical_success"
            success = True
        elif roll == 1:
            crit = "critical_failure"
            success = False

        # Log event
        detail = (
            f"{char['name']} rolled {skill_name}: "
            f"d20({roll}) + {modifier} = {total} vs DC {dc} — "
            f"{'SUCCESS' if success else 'FAILURE'}"
        )
        queries.log_event(conn, "skill_check", actor_id=character_id, detail=detail, is_public=1)

    return {
        "skill": skill_name,
        "roll": roll,
        "modifier": modifier,
        "total": total,
        "dc": dc,
        "success": success,
        "critical": crit,
        "character_name": char["name"],
    }
