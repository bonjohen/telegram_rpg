"""NPC service — disposition, conversation hooks."""

import json

from src.db import queries
from src.db.connection import get_db


def get_disposition(npc_name: str) -> int | None:
    """Get current disposition for an NPC."""
    with get_db() as conn:
        npc = queries.get_npc(conn, npc_name)
        if not npc:
            return None
        return npc["disposition"]


def modify_disposition(npc_name: str, delta: int) -> dict:
    """Change NPC disposition by delta. Returns updated NPC info."""
    with get_db() as conn:
        npc = queries.get_npc(conn, npc_name)
        if not npc:
            raise ValueError(f"NPC '{npc_name}' not found")
        queries.update_npc_disposition(conn, npc["id"], delta)
        updated = queries.get_npc(conn, npc_name)
    return {
        "npc": npc_name,
        "old_disposition": npc["disposition"],
        "new_disposition": updated["disposition"],
    }


def talk_to_npc(character_id: int, npc_name: str) -> dict:
    """Have a conversation with an NPC. May reveal info based on disposition."""
    with get_db() as conn:
        npc = queries.get_npc(conn, npc_name)
        if not npc:
            raise ValueError(f"NPC '{npc_name}' not found")
        if not npc["is_present"]:
            raise ValueError(f"{npc_name} is not in the inn right now")

        hooks = json.loads(npc["conversation_hooks"]) if npc["conversation_hooks"] else []
        secrets = json.loads(npc["secrets"]) if npc["secrets"] else []
        disposition = npc["disposition"]

        # Build response based on disposition
        if disposition >= 70 and secrets:
            # High disposition — may reveal a secret
            secret = secrets[0]
            response = f'{npc_name} leans close and whispers: "{secret}"'
            queries.log_event(
                conn,
                "npc_talk",
                actor_id=character_id,
                detail=f"Spoke with {npc_name} (friendly)",
                is_public=1,
            )
            queries.log_secret(conn, character_id, "npc_secret", secret)
        elif disposition >= 40:
            response = f"{npc_name} nods in greeting and seems willing to chat."
            queries.log_event(
                conn,
                "npc_talk",
                actor_id=character_id,
                detail=f"Spoke with {npc_name}",
                is_public=1,
            )
        else:
            response = f"{npc_name} eyes you warily and turns away."
            queries.log_event(
                conn,
                "npc_talk",
                actor_id=character_id,
                detail=f"Tried to speak with {npc_name} (cold)",
                is_public=1,
            )

        # Slight disposition boost for talking
        queries.update_npc_disposition(conn, npc["id"], 2)

    return {
        "npc": npc_name,
        "role": npc["role"],
        "response": response,
        "disposition": disposition,
        "hooks": hooks,
    }
