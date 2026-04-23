"""Tests for database schema, seed loading, and basic CRUD."""

import sqlite3

import pytest

from scripts.seed import seed_all
from src.db import queries
from src.db.connection import get_db


class TestSchemaCreation:
    def test_all_tables_exist(self, db_path):
        with get_db() as conn:
            tables = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            ).fetchall()
            table_names = {r["name"] for r in tables}

        expected = {
            "players",
            "characters",
            "character_stats",
            "inventory_items",
            "equipped_items",
            "skills",
            "character_skills",
            "spells",
            "character_spells",
            "conditions",
            "npcs",
            "inn_state",
            "transactions",
            "message_events",
            "secret_events",
            "encounters",
            "turn_order",
        }
        assert expected.issubset(table_names)

    def test_foreign_keys_enabled(self, db_path):
        with get_db() as conn:
            result = conn.execute("PRAGMA foreign_keys").fetchone()
            assert result[0] == 1


class TestSeedLoading:
    def test_seed_all_loads_without_error(self, db_path):
        seed_all(db_path)

    def test_seed_creates_npcs(self, db_path):
        seed_all(db_path)
        with get_db() as conn:
            npcs = queries.get_all_npcs(conn)
        assert len(npcs) == 5
        names = {n["name"] for n in npcs}
        assert "Bran Ironkettle" in names

    def test_seed_creates_inn_state(self, db_path):
        seed_all(db_path)
        with get_db() as conn:
            inn = queries.get_inn_state(conn)
        assert inn is not None
        assert inn["time_of_day"] == "evening"

    def test_seed_creates_skills(self, db_path):
        seed_all(db_path)
        with get_db() as conn:
            rows = conn.execute("SELECT COUNT(*) as c FROM skills").fetchone()
        assert rows["c"] == 10

    def test_seed_creates_spells(self, db_path):
        seed_all(db_path)
        with get_db() as conn:
            rows = conn.execute("SELECT COUNT(*) as c FROM spells").fetchone()
        assert rows["c"] == 6

    def test_seed_idempotent(self, db_path):
        seed_all(db_path)
        seed_all(db_path)
        with get_db() as conn:
            npcs = queries.get_all_npcs(conn)
        assert len(npcs) == 5


class TestPlayerCRUD:
    def test_create_and_get_player(self, db_path):
        with get_db() as conn:
            queries.create_player(conn, telegram_id=12345, username="testuser", display_name="Test")
            player = queries.get_player_by_telegram_id(conn, 12345)

        assert player is not None
        assert player["telegram_id"] == 12345
        assert player["username"] == "testuser"

    def test_duplicate_telegram_id_raises(self, db_path):
        with get_db() as conn:
            queries.create_player(conn, telegram_id=99, username="a", display_name="A")
        with pytest.raises(sqlite3.IntegrityError), get_db() as conn:
            queries.create_player(conn, telegram_id=99, username="b", display_name="B")


class TestCharacterCRUD:
    def test_create_and_get_character(self, db_path):
        with get_db() as conn:
            pid = queries.create_player(conn, telegram_id=1, username="u", display_name="U")
            queries.create_character(conn, player_id=pid, name="Aldric", archetype="warrior")
            char = queries.get_character_by_player_id(conn, pid)

        assert char is not None
        assert char["name"] == "Aldric"
        assert char["hp"] == 20
        assert char["gold"] == 50

    def test_update_character(self, db_path):
        with get_db() as conn:
            pid = queries.create_player(conn, telegram_id=2, username="u2", display_name="U2")
            cid = queries.create_character(conn, player_id=pid, name="Bel", archetype="mage")
            queries.update_character(conn, cid, hp=15, gold=30)
            char = queries.get_character_by_id(conn, cid)

        assert char["hp"] == 15
        assert char["gold"] == 30


class TestInventoryCRUD:
    def test_add_and_get_inventory(self, db_path):
        with get_db() as conn:
            pid = queries.create_player(conn, telegram_id=3, username="u3", display_name="U3")
            cid = queries.create_character(conn, player_id=pid, name="Cal", archetype="rogue")
            queries.add_inventory_item(
                conn, cid, "Dagger", "weapon", category="weapon", equippable=1, slot="main_hand"
            )
            items = queries.get_inventory(conn, cid)

        assert len(items) == 1
        assert items[0]["item_name"] == "Dagger"

    def test_stackable_items(self, db_path):
        with get_db() as conn:
            pid = queries.create_player(conn, telegram_id=4, username="u4", display_name="U4")
            cid = queries.create_character(conn, player_id=pid, name="Dan", archetype="mage")
            queries.add_inventory_item(conn, cid, "Torch", "tool", quantity=1)
            queries.add_inventory_item(conn, cid, "Torch", "tool", quantity=2)
            items = queries.get_inventory(conn, cid)

        assert len(items) == 1
        assert items[0]["quantity"] == 3

    def test_remove_inventory_item(self, db_path):
        with get_db() as conn:
            pid = queries.create_player(conn, telegram_id=5, username="u5", display_name="U5")
            cid = queries.create_character(conn, player_id=pid, name="Eve", archetype="cleric")
            item_id = queries.add_inventory_item(conn, cid, "Potion", "consumable", quantity=3)
            queries.remove_inventory_item(conn, item_id, quantity=2)
            items = queries.get_inventory(conn, cid)

        assert items[0]["quantity"] == 1


class TestEquipment:
    def test_equip_and_get(self, db_path):
        with get_db() as conn:
            pid = queries.create_player(conn, telegram_id=6, username="u6", display_name="U6")
            cid = queries.create_character(conn, player_id=pid, name="Finn", archetype="warrior")
            item_id = queries.add_inventory_item(
                conn, cid, "Sword", "weapon", equippable=1, slot="main_hand"
            )
            queries.equip_item(conn, cid, item_id, "main_hand")
            equipped = queries.get_equipped_items(conn, cid)

        assert len(equipped) == 1
        assert equipped[0]["slot"] == "main_hand"
        assert equipped[0]["item_name"] == "Sword"

    def test_unequip(self, db_path):
        with get_db() as conn:
            pid = queries.create_player(conn, telegram_id=7, username="u7", display_name="U7")
            cid = queries.create_character(conn, player_id=pid, name="Gwen", archetype="ranger")
            item_id = queries.add_inventory_item(
                conn, cid, "Shield", "armor", equippable=1, slot="off_hand"
            )
            queries.equip_item(conn, cid, item_id, "off_hand")
            queries.unequip_item(conn, cid, "off_hand")
            equipped = queries.get_equipped_items(conn, cid)

        assert len(equipped) == 0


class TestEventLogging:
    def test_log_and_get_events(self, db_path):
        with get_db() as conn:
            pid = queries.create_player(conn, telegram_id=8, username="u8", display_name="U8")
            cid = queries.create_character(conn, player_id=pid, name="Hal", archetype="bard")
            queries.log_event(conn, "join", actor_id=cid, detail="Hal entered the inn")
            queries.log_event(conn, "buy", actor_id=cid, detail="Bought an ale")
            events = queries.get_recent_events(conn, limit=10)

        assert len(events) == 2

    def test_log_secret(self, db_path):
        with get_db() as conn:
            pid = queries.create_player(conn, telegram_id=9, username="u9", display_name="U9")
            cid = queries.create_character(conn, player_id=pid, name="Ivy", archetype="rogue")
            queries.log_secret(conn, cid, "perception", "Noticed a hidden door")
            rows = conn.execute(
                "SELECT * FROM secret_events WHERE character_id = ?", (cid,)
            ).fetchall()

        assert len(rows) == 1
        assert rows[0]["detail"] == "Noticed a hidden door"
