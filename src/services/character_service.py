"""Character creation and management service."""

from src.db import queries
from src.db.connection import get_db

DEFAULT_STATS = {
    "strength": 10,
    "dexterity": 10,
    "constitution": 10,
    "intelligence": 10,
    "wisdom": 10,
    "charisma": 10,
}

ARCHETYPE_BONUSES = {
    "warrior": {"strength": 2, "constitution": 1},
    "mage": {"intelligence": 2, "wisdom": 1},
    "rogue": {"dexterity": 2, "charisma": 1},
    "cleric": {"wisdom": 2, "constitution": 1},
    "bard": {"charisma": 2, "dexterity": 1},
    "ranger": {"dexterity": 2, "wisdom": 1},
}

STARTER_ITEMS = [
    {
        "item_name": "Rusty Dagger",
        "item_type": "weapon",
        "category": "weapon",
        "equippable": 1,
        "slot": "main_hand",
        "description": "A short blade with a chipped edge.",
        "sell_value": 2,
    },
    {
        "item_name": "Traveler's Cloak",
        "item_type": "armor",
        "category": "accessory",
        "equippable": 1,
        "slot": "accessory",
        "description": "A warm wool cloak.",
        "sell_value": 3,
    },
    {
        "item_name": "Healing Potion",
        "item_type": "consumable",
        "category": "consumable",
        "consumable": 1,
        "description": "Restores 8 HP.",
        "sell_value": 5,
    },
]

VALID_ARCHETYPES = list(ARCHETYPE_BONUSES.keys())


def create_player(telegram_id: int, username: str | None, display_name: str | None) -> dict:
    """Create a player record if it doesn't exist. Returns the player dict."""
    with get_db() as conn:
        existing = queries.get_player_by_telegram_id(conn, telegram_id)
        if existing:
            return existing
        queries.create_player(conn, telegram_id, username, display_name)
        return queries.get_player_by_telegram_id(conn, telegram_id)


def create_character(player_id: int, name: str, archetype: str, description: str = "") -> dict:
    """Create a character with default stats, starter items, and skills."""
    with get_db() as conn:
        # Check for existing active character
        existing = queries.get_character_by_player_id(conn, player_id)
        if existing:
            raise ValueError("Player already has an active character")

        cid = queries.create_character(conn, player_id, name, archetype, description)

        # Set stats with archetype bonuses
        bonuses = ARCHETYPE_BONUSES.get(archetype, {})
        for stat_name, base in DEFAULT_STATS.items():
            bonus = bonuses.get(stat_name, 0)
            queries.set_character_stat(conn, cid, stat_name, base + bonus)

        # Give starter items
        for item in STARTER_ITEMS:
            queries.add_inventory_item(conn, cid, **item)

        # Give all skills at base modifier
        all_skills = conn.execute("SELECT id FROM skills").fetchall()
        for skill_row in all_skills:
            queries.add_character_skill(conn, cid, skill_row["id"], modifier=0)

        # Give starter spells based on archetype
        if archetype in ("mage", "cleric", "bard"):
            minor_heal = conn.execute("SELECT id FROM spells WHERE name = 'Minor Heal'").fetchone()
            if minor_heal:
                queries.add_character_spell(conn, cid, minor_heal["id"])
            if archetype == "mage":
                spark = conn.execute("SELECT id FROM spells WHERE name = 'Spark'").fetchone()
                if spark:
                    queries.add_character_spell(conn, cid, spark["id"])

        return queries.get_character_by_id(conn, cid)


def get_character_for_telegram_user(telegram_id: int) -> dict | None:
    """Get the active character for a Telegram user, or None."""
    with get_db() as conn:
        player = queries.get_player_by_telegram_id(conn, telegram_id)
        if not player:
            return None
        return queries.get_character_by_player_id(conn, player["id"])


def get_character_full(telegram_id: int) -> dict | None:
    """Get character with stats, inventory, equipment, conditions."""
    with get_db() as conn:
        player = queries.get_player_by_telegram_id(conn, telegram_id)
        if not player:
            return None
        char = queries.get_character_by_player_id(conn, player["id"])
        if not char:
            return None
        char["stats"] = queries.get_character_stats(conn, char["id"])
        char["inventory"] = queries.get_inventory(conn, char["id"])
        char["equipped"] = queries.get_equipped_items(conn, char["id"])
        char["skills"] = queries.get_character_skills(conn, char["id"])
        char["spells"] = queries.get_character_spells(conn, char["id"])
        char["conditions"] = queries.get_conditions(conn, char["id"])
        return char
