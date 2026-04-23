"""Rumor service — selection, dedup, optional gates."""

import json
import random
from pathlib import Path

from src.db import queries
from src.db.connection import get_db


def get_rumor_pool() -> list[dict]:
    """Load rumors from seed data."""
    rumor_path = Path(__file__).parent.parent.parent / "seeds" / "rumors.json"
    with open(rumor_path) as f:
        return json.load(f)


def listen_for_rumor(character_id: int) -> dict:
    """Pick a rumor the character hasn't heard yet. Returns rumor info."""
    pool = get_rumor_pool()

    with get_db() as conn:
        # Get previously heard rumors from events
        heard_events = conn.execute(
            "SELECT detail FROM message_events WHERE actor_id = ? AND event_type = 'rumor'",
            (character_id,),
        ).fetchall()
        heard_texts = {e["detail"] for e in heard_events}

        # Filter to unheard, non-gated rumors (public or no persuasion required)
        available = [
            r
            for r in pool
            if r["text"] not in heard_texts
            and not r.get("requires_persuasion", False)
            and r.get("gold_cost", 0) == 0
        ]

        if not available:
            # Try all unheard rumors including gated ones
            available = [r for r in pool if r["text"] not in heard_texts]

        if not available:
            return {"rumor": None, "message": "You've heard all the rumors circulating tonight."}

        rumor = random.choice(available)

        # Check gold cost
        gold_cost = rumor.get("gold_cost", 0)
        if gold_cost > 0:
            char = queries.get_character_by_id(conn, character_id)
            if char["gold"] < gold_cost:
                return {
                    "rumor": None,
                    "message": f"Someone might talk, but it'll cost {gold_cost} gold...",
                }
            queries.update_character(conn, character_id, gold=char["gold"] - gold_cost)

        # Log the rumor as heard
        is_public = 1 if rumor.get("type") == "public" else 0
        queries.log_event(
            conn, "rumor", actor_id=character_id, detail=rumor["text"], is_public=is_public
        )

    return {
        "rumor": rumor["text"],
        "type": rumor.get("type", "public"),
        "message": "You lean in and catch a whisper...",
    }
