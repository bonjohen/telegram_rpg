"""Tests for character creation and onboarding flow."""

import pytest

from scripts.seed import seed_all
from src.db import queries
from src.db.connection import get_db
from src.services.character_service import (
    VALID_ARCHETYPES,
    create_character,
    create_player,
    get_character_for_telegram_user,
    get_character_full,
)


class TestPlayerCreation:
    def test_create_player_new(self, db_path):
        player = create_player(111, "alice", "Alice")
        assert player["telegram_id"] == 111
        assert player["username"] == "alice"

    def test_create_player_idempotent(self, db_path):
        p1 = create_player(222, "bob", "Bob")
        p2 = create_player(222, "bob", "Bob")
        assert p1["id"] == p2["id"]


class TestCharacterCreation:
    def test_create_character_basic(self, db_path):
        seed_all(db_path)
        player = create_player(333, "carol", "Carol")
        char = create_character(player["id"], "Aldric", "warrior", "A tall warrior")
        assert char["name"] == "Aldric"
        assert char["archetype"] == "warrior"
        assert char["hp"] == 20
        assert char["gold"] == 50

    def test_character_gets_stats(self, db_path):
        seed_all(db_path)
        player = create_player(334, "dave", "Dave")
        char = create_character(player["id"], "Zara", "mage")
        with get_db() as conn:
            stats = queries.get_character_stats(conn, char["id"])
        stat_dict = {s["stat_name"]: s["base_value"] for s in stats}
        # Mage gets +2 INT, +1 WIS
        assert stat_dict["intelligence"] == 12
        assert stat_dict["wisdom"] == 11
        assert stat_dict["strength"] == 10

    def test_character_gets_starter_items(self, db_path):
        seed_all(db_path)
        player = create_player(335, "eve", "Eve")
        char = create_character(player["id"], "Pip", "rogue")
        with get_db() as conn:
            items = queries.get_inventory(conn, char["id"])
        item_names = {i["item_name"] for i in items}
        assert "Rusty Dagger" in item_names
        assert "Healing Potion" in item_names

    def test_character_gets_skills(self, db_path):
        seed_all(db_path)
        player = create_player(336, "frank", "Frank")
        char = create_character(player["id"], "Gareth", "warrior")
        with get_db() as conn:
            skills = queries.get_character_skills(conn, char["id"])
        assert len(skills) == 10

    def test_mage_gets_spells(self, db_path):
        seed_all(db_path)
        player = create_player(337, "grace", "Grace")
        char = create_character(player["id"], "Lyra", "mage")
        with get_db() as conn:
            spells = queries.get_character_spells(conn, char["id"])
        spell_names = {s["name"] for s in spells}
        assert "Minor Heal" in spell_names
        assert "Spark" in spell_names

    def test_warrior_gets_no_spells(self, db_path):
        seed_all(db_path)
        player = create_player(338, "hank", "Hank")
        char = create_character(player["id"], "Bjorn", "warrior")
        with get_db() as conn:
            spells = queries.get_character_spells(conn, char["id"])
        assert len(spells) == 0

    def test_duplicate_character_raises(self, db_path):
        seed_all(db_path)
        player = create_player(339, "ivy", "Ivy")
        create_character(player["id"], "First", "warrior")
        with pytest.raises(ValueError, match="already has an active character"):
            create_character(player["id"], "Second", "mage")

    def test_all_archetypes_valid(self, db_path):
        seed_all(db_path)
        for i, arch in enumerate(VALID_ARCHETYPES):
            player = create_player(400 + i, f"user{i}", f"User{i}")
            char = create_character(player["id"], f"Char{i}", arch)
            assert char["archetype"] == arch


class TestCharacterLookup:
    def test_get_character_for_telegram_user(self, db_path):
        seed_all(db_path)
        player = create_player(500, "test", "Test")
        create_character(player["id"], "Finder", "rogue")
        char = get_character_for_telegram_user(500)
        assert char is not None
        assert char["name"] == "Finder"

    def test_get_character_for_unknown_user(self, db_path):
        assert get_character_for_telegram_user(999) is None

    def test_get_character_full(self, db_path):
        seed_all(db_path)
        player = create_player(501, "full", "Full")
        create_character(player["id"], "FullChar", "bard")
        full = get_character_full(501)
        assert full is not None
        assert "stats" in full
        assert "inventory" in full
        assert "equipped" in full
        assert "skills" in full
        assert "spells" in full
        assert "conditions" in full
