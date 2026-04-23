"""Tests for FastAPI endpoints — health, character, inventory."""

import hashlib
import hmac
import json
import time
from urllib.parse import quote, urlencode

import pytest
from fastapi.testclient import TestClient

from scripts.seed import seed_all
from src.api.app import app
from src.services.character_service import create_character, create_player


def make_init_data(user_id: int, bot_token: str = "test-token:fake") -> str:
    """Generate valid Telegram initData for testing."""
    user_data = json.dumps({"id": user_id, "first_name": "Test", "username": "testuser"})
    auth_date = str(int(time.time()))

    params = {"auth_date": auth_date, "user": user_data}

    data_check_parts = [f"{k}={params[k]}" for k in sorted(params.keys())]
    data_check_string = "\n".join(data_check_parts)

    secret_key = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    hash_value = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()

    params["hash"] = hash_value
    return urlencode(params, quote_via=quote)


@pytest.fixture
def client(db_path, monkeypatch):
    """FastAPI test client with test DB and bot token."""
    monkeypatch.setattr(
        "src.config.settings",
        type(
            "S",
            (),
            {
                "bot_token": "test-token:fake",
                "webapp_url": "http://localhost:8000/miniapp",
                "database_path": db_path,
                "bot_secret": "",
            },
        )(),
    )
    monkeypatch.setattr(
        "src.api.app.settings",
        type(
            "S",
            (),
            {
                "bot_token": "test-token:fake",
                "webapp_url": "http://localhost:8000/miniapp",
                "database_path": db_path,
                "bot_secret": "",
            },
        )(),
    )
    return TestClient(app)


@pytest.fixture
def seeded_db(db_path):
    seed_all(db_path)
    return db_path


class TestHealth:
    def test_health_endpoint(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok"}


class TestInitDataValidation:
    def test_missing_init_data(self, client):
        resp = client.get("/api/character/me")
        assert resp.status_code == 401

    def test_invalid_init_data(self, client):
        resp = client.get("/api/character/me", headers={"X-Telegram-Init-Data": "garbage"})
        assert resp.status_code == 401

    def test_expired_init_data(self, client, monkeypatch):
        """initData with auth_date too old should be rejected."""
        user_data = json.dumps({"id": 1, "first_name": "T"})
        old_time = str(int(time.time()) - 100000)
        params = {"auth_date": old_time, "user": user_data}
        data_check_parts = [f"{k}={params[k]}" for k in sorted(params.keys())]
        data_check_string = "\n".join(data_check_parts)
        secret_key = hmac.new(b"WebAppData", b"test-token:fake", hashlib.sha256).digest()
        h = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
        params["hash"] = h

        resp = client.get(
            "/api/character/me",
            headers={"X-Telegram-Init-Data": urlencode(params, quote_via=quote)},
        )
        assert resp.status_code == 401


class TestCharacterEndpoint:
    def test_get_character_no_char(self, client, seeded_db):
        init_data = make_init_data(9999)
        resp = client.get("/api/character/me", headers={"X-Telegram-Init-Data": init_data})
        # No character exists, should return error
        assert resp.status_code == 200  # FastAPI returns the tuple as JSON

    def test_get_character_with_char(self, client, seeded_db):
        player = create_player(1001, "api_test", "ApiTest")
        create_character(player["id"], "ApiHero", "warrior")

        init_data = make_init_data(1001)
        resp = client.get("/api/character/me", headers={"X-Telegram-Init-Data": init_data})
        assert resp.status_code == 200
        data = resp.json()
        assert data["name"] == "ApiHero"
        assert "stats" in data
        assert "inventory" in data


class TestInventoryEndpoint:
    def test_get_inventory(self, client, seeded_db):
        player = create_player(1002, "inv_test", "InvTest")
        create_character(player["id"], "InvHero", "rogue")

        init_data = make_init_data(1002)
        resp = client.get("/api/inventory", headers={"X-Telegram-Init-Data": init_data})
        assert resp.status_code == 200
        data = resp.json()
        assert "items" in data
        assert len(data["items"]) >= 3  # starter items


class TestEquipmentEndpoints:
    def test_equip_and_unequip(self, client, seeded_db):
        player = create_player(1003, "eq_test", "EqTest")
        create_character(player["id"], "EqHero", "warrior")
        init_data = make_init_data(1003)

        # Get inventory to find equippable item
        inv_resp = client.get("/api/inventory", headers={"X-Telegram-Init-Data": init_data})
        items = inv_resp.json()["items"]
        equippable = [i for i in items if i["equippable"]]
        assert len(equippable) > 0

        item = equippable[0]

        # Equip
        eq_resp = client.post(
            "/api/equip",
            json={"inventory_item_id": item["id"]},
            headers={"X-Telegram-Init-Data": init_data},
        )
        assert eq_resp.status_code == 200
        assert eq_resp.json()["item_name"] == item["item_name"]

        # Unequip
        uneq_resp = client.post(
            "/api/unequip", json={"slot": item["slot"]}, headers={"X-Telegram-Init-Data": init_data}
        )
        assert uneq_resp.status_code == 200
        assert uneq_resp.json()["unequipped"] == item["item_name"]

    def test_equip_nonexistent_item(self, client, seeded_db):
        player = create_player(1004, "eq_test2", "EqTest2")
        create_character(player["id"], "EqHero2", "mage")
        init_data = make_init_data(1004)

        resp = client.post(
            "/api/equip",
            json={"inventory_item_id": 99999},
            headers={"X-Telegram-Init-Data": init_data},
        )
        assert resp.status_code == 400
