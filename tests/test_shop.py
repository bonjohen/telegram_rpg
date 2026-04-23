"""Tests for shop service."""

import pytest

from scripts.seed import seed_all
from src.db import queries
from src.db.connection import get_db
from src.services.character_service import create_character, create_player
from src.services.shop_service import buy_item, get_menu


class TestShopMenu:
    def test_menu_loads(self, db_path):
        menu = get_menu()
        assert len(menu) > 0
        assert any(m["name"] == "Ale" for m in menu)


class TestBuyItem:
    def test_buy_success(self, db_path):
        seed_all(db_path)
        player = create_player(800, "buyer", "Buyer")
        char = create_character(player["id"], "Shopper", "warrior")

        result = buy_item(char["id"], "Ale")
        assert result["item"] == "Ale"
        assert result["price"] == 2
        assert result["gold_remaining"] == 48

        # Check inventory has the ale
        with get_db() as conn:
            items = queries.get_inventory(conn, char["id"])
        ale = [i for i in items if i["item_name"] == "Ale"]
        assert len(ale) == 1

    def test_buy_insufficient_gold(self, db_path):
        seed_all(db_path)
        player = create_player(801, "poor", "Poor")
        char = create_character(player["id"], "Broke", "rogue")

        # Drain gold
        with get_db() as conn:
            queries.update_character(conn, char["id"], gold=1)

        with pytest.raises(ValueError, match="Not enough gold"):
            buy_item(char["id"], "Roast Pheasant")

    def test_buy_invalid_item(self, db_path):
        seed_all(db_path)
        player = create_player(802, "confused", "Confused")
        char = create_character(player["id"], "Lost", "bard")

        with pytest.raises(ValueError, match="not on the menu"):
            buy_item(char["id"], "Dragon Steak")

    def test_buy_logs_transaction(self, db_path):
        seed_all(db_path)
        player = create_player(803, "logger", "Logger")
        char = create_character(player["id"], "Tracker", "cleric")

        buy_item(char["id"], "Bread and Cheese")

        with get_db() as conn:
            txns = conn.execute(
                "SELECT * FROM transactions WHERE character_id = ?", (char["id"],)
            ).fetchall()
        assert len(txns) == 1
        assert txns[0]["transaction_type"] == "purchase"
        assert txns[0]["gold_change"] == -1
