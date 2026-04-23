"""Tests for rest service."""

import pytest

from scripts.seed import seed_all
from src.db import queries
from src.db.connection import get_db
from src.services.character_service import create_character, create_player
from src.services.rest_service import rest


class TestBarRest:
    def test_bar_rest_recovers_partial(self, db_path):
        seed_all(db_path)
        player = create_player(810, "rester", "Rester")
        char = create_character(player["id"], "Tired", "warrior")

        # Damage the character
        with get_db() as conn:
            queries.update_character(conn, char["id"], hp=10, mana=5)

        result = rest(char["id"], rent_room=False)
        assert result["type"] == "bar_rest"
        assert result["hp_restored"] == 5
        assert result["mana_restored"] == 3
        assert result["hp"] == 15
        assert result["mana"] == 8

    def test_bar_rest_no_overmax(self, db_path):
        seed_all(db_path)
        player = create_player(811, "full", "Full")
        char = create_character(player["id"], "Healthy", "mage")

        result = rest(char["id"], rent_room=False)
        assert result["hp_restored"] == 0
        assert result["mana_restored"] == 0


class TestRoomRest:
    def test_room_rest_full_recovery(self, db_path):
        seed_all(db_path)
        player = create_player(812, "sleeper", "Sleeper")
        char = create_character(player["id"], "Exhausted", "cleric")

        with get_db() as conn:
            queries.update_character(conn, char["id"], hp=1, mana=1)

        result = rest(char["id"], rent_room=True)
        assert result["type"] == "full_rest"
        assert result["hp"] == 20
        assert result["mana"] == 10
        assert result["gold_spent"] == 15

    def test_room_rest_insufficient_gold(self, db_path):
        seed_all(db_path)
        player = create_player(813, "broke", "Broke")
        char = create_character(player["id"], "Penniless", "rogue")

        with get_db() as conn:
            queries.update_character(conn, char["id"], gold=5)

        with pytest.raises(ValueError, match="Not enough gold"):
            rest(char["id"], rent_room=True)

    def test_room_rest_clears_conditions(self, db_path):
        seed_all(db_path)
        player = create_player(814, "cond", "Cond")
        char = create_character(player["id"], "Afflicted", "bard")

        with get_db() as conn:
            queries.add_condition(conn, char["id"], "Poisoned", "Feeling sick")

        rest(char["id"], rent_room=True)

        with get_db() as conn:
            conditions = queries.get_conditions(conn, char["id"])
        assert len(conditions) == 0
