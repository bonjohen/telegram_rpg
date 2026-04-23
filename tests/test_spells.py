"""Tests for spell casting service."""

import pytest

from scripts.seed import seed_all
from src.db import queries
from src.db.connection import get_db
from src.services.character_service import create_character, create_player
from src.services.spell_service import cast_spell


class TestSpellCasting:
    def test_cast_minor_heal(self, db_path):
        seed_all(db_path)
        player = create_player(910, "healer", "Healer")
        char = create_character(player["id"], "Cleric", "cleric")

        # Damage the character first
        with get_db() as conn:
            queries.update_character(conn, char["id"], hp=10)

        result = cast_spell(char["id"], "Minor Heal")
        assert result["spell"] == "Minor Heal"
        assert result["mana_cost"] == 3
        assert result["mana_remaining"] == 7

        # Check HP was restored
        with get_db() as conn:
            updated = queries.get_character_by_id(conn, char["id"])
        assert updated["hp"] == 15

    def test_cast_spark(self, db_path):
        seed_all(db_path)
        player = create_player(911, "zapper", "Zapper")
        char = create_character(player["id"], "Mage", "mage")

        result = cast_spell(char["id"], "Spark")
        assert result["spell"] == "Spark"
        assert result["mana_cost"] == 2
        assert "damage" in result["result"].lower()

    def test_insufficient_mana(self, db_path):
        seed_all(db_path)
        player = create_player(912, "empty", "Empty")
        char = create_character(player["id"], "Drained", "mage")

        with get_db() as conn:
            queries.update_character(conn, char["id"], mana=0)

        with pytest.raises(ValueError, match="Not enough mana"):
            cast_spell(char["id"], "Spark")

    def test_unknown_spell_raises(self, db_path):
        seed_all(db_path)
        player = create_player(913, "faker", "Faker")
        char = create_character(player["id"], "Pretender", "mage")

        with pytest.raises(ValueError, match="don't know"):
            cast_spell(char["id"], "Fireball")

    def test_warrior_has_no_spells(self, db_path):
        seed_all(db_path)
        player = create_player(914, "fighter", "Fighter")
        char = create_character(player["id"], "Brute", "warrior")

        with pytest.raises(ValueError, match="don't know"):
            cast_spell(char["id"], "Minor Heal")

    def test_shield_of_light_adds_condition(self, db_path):
        seed_all(db_path)
        player = create_player(915, "shield", "Shield")
        char = create_character(player["id"], "Guardian", "cleric")

        # Give the spell to this character
        with get_db() as conn:
            spell = conn.execute("SELECT id FROM spells WHERE name = 'Shield of Light'").fetchone()
            queries.add_character_spell(conn, char["id"], spell["id"])

        result = cast_spell(char["id"], "Shield of Light")
        assert "barrier" in result["result"].lower()

        with get_db() as conn:
            conditions = queries.get_conditions(conn, char["id"])
        assert any(c["condition_name"] == "Shielded" for c in conditions)
