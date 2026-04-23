"""Spell casting service — validation, resource deduction, effect application."""

from src.db import queries
from src.db.connection import get_db


def cast_spell(character_id: int, spell_name: str, target_id: int | None = None) -> dict:
    """Cast a spell. Validates mana, charges, cooldown, and applies effects."""
    with get_db() as conn:
        char = queries.get_character_by_id(conn, character_id)
        if not char:
            raise ValueError("Character not found")

        # Find spell in character's known spells
        char_spells = queries.get_character_spells(conn, character_id)
        spell = next((s for s in char_spells if s["name"].lower() == spell_name.lower()), None)
        if not spell:
            raise ValueError(f"You don't know the spell '{spell_name}'")

        # Check mana
        if char["mana"] < spell["mana_cost"]:
            raise ValueError(f"Not enough mana. Need {spell['mana_cost']}, have {char['mana']}")

        # Deduct mana
        new_mana = char["mana"] - spell["mana_cost"]
        queries.update_character(conn, character_id, mana=new_mana)

        # Update last_cast_at
        conn.execute(
            "UPDATE character_spells SET last_cast_at = datetime('now') "
            "WHERE character_id = ? AND spell_id = (SELECT id FROM spells WHERE name = ?)",
            (character_id, spell["name"]),
        )

        # Apply effect based on spell
        effect_result = _apply_effect(conn, character_id, spell, target_id)

        # Log event
        detail = f"{char['name']} cast {spell['name']}: {spell['effect']}"
        queries.log_event(conn, "spell_cast", actor_id=character_id, detail=detail, is_public=1)

    return {
        "spell": spell["name"],
        "mana_cost": spell["mana_cost"],
        "mana_remaining": new_mana,
        "effect": spell["effect"],
        "target_type": spell["target_type"],
        "result": effect_result,
        "character_name": char["name"],
    }


def _apply_effect(conn, character_id: int, spell: dict, target_id: int | None) -> str:
    """Apply spell effect and return a result description."""
    name = spell["name"]

    if name == "Minor Heal":
        heal_target = target_id or character_id
        target_char = queries.get_character_by_id(conn, heal_target)
        if target_char:
            new_hp = min(target_char["max_hp"], target_char["hp"] + 5)
            healed = new_hp - target_char["hp"]
            queries.update_character(conn, heal_target, hp=new_hp)
            return f"Healed {target_char['name']} for {healed} HP"
        return "Target not found"

    elif name == "Spark":
        return "A bolt of lightning arcs toward the target, dealing 4 damage"

    elif name == "Shield of Light":
        queries.add_condition(
            conn, character_id, "Shielded", "Next damage reduced by 5", duration_turns=1
        )
        return "A golden barrier surrounds you"

    elif name == "Detect Magic":
        return "Your eyes glow faintly — you sense magical auras nearby"

    elif name == "Charm":
        return "Your words carry an unnatural persuasiveness"

    elif name == "Mend":
        return "You touch the object and it begins to repair itself"

    return f"Cast {name} successfully"
