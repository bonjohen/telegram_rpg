"""Load JSON seed data into the database."""

import json
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.db import queries
from src.db.connection import get_db, init_db, set_db_path


def load_json(filename: str) -> dict | list:
    seed_dir = Path(__file__).parent.parent / "seeds"
    with open(seed_dir / filename) as f:
        return json.load(f)


def seed_all(db_path: str | None = None) -> None:
    if db_path:
        set_db_path(db_path)

    init_db()

    with get_db() as conn:
        # Inn state
        inn = load_json("inn.json")
        existing = queries.get_inn_state(conn)
        if not existing:
            queries.create_inn_state(
                conn,
                time_of_day=inn["time_of_day"],
                crowd_level=inn["crowd_level"],
                noise_level=inn["noise_level"],
                rooms_available=inn["rooms_available"],
            )
            print(f"Seeded inn: {inn['name']}")

        # NPCs
        npcs = load_json("npcs.json")
        for npc in npcs:
            queries.create_npc(
                conn,
                name=npc["name"],
                role=npc["role"],
                description=npc["description"],
                disposition=npc["disposition"],
                conversation_hooks=json.dumps(npc["conversation_hooks"]),
                secrets=json.dumps(npc["secrets"]),
            )
        print(f"Seeded {len(npcs)} NPCs")

        # Skills
        skills = load_json("skills.json")
        for skill in skills:
            queries.create_skill(
                conn,
                name=skill["name"],
                description=skill["description"],
                base_modifier=skill["base_modifier"],
            )
        print(f"Seeded {len(skills)} skills")

        # Spells
        spells = load_json("spells.json")
        for spell in spells:
            queries.create_spell(
                conn,
                name=spell["name"],
                description=spell["description"],
                mana_cost=spell["mana_cost"],
                target_type=spell["target_type"],
                effect=spell["effect"],
                cooldown_turns=spell["cooldown_turns"],
                max_charges=spell["max_charges"],
            )
        print(f"Seeded {len(spells)} spells")

        print("Seeding complete.")


if __name__ == "__main__":
    seed_all()
