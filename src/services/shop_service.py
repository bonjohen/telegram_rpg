"""Shop service — purchase validation, gold deduction, inventory insertion."""

import json
from pathlib import Path

from src.db import queries
from src.db.connection import get_db


def get_menu() -> list[dict]:
    """Load inn menu from seed data."""
    menu_path = Path(__file__).parent.parent.parent / "seeds" / "menu.json"
    with open(menu_path) as f:
        return json.load(f)


def buy_item(character_id: int, item_name: str) -> dict:
    """Purchase an item from the menu. Validates gold and applies purchase."""
    menu = get_menu()
    menu_item = next((m for m in menu if m["name"] == item_name), None)
    if not menu_item:
        raise ValueError(f"'{item_name}' is not on the menu")

    price = menu_item["price"]

    with get_db() as conn:
        char = queries.get_character_by_id(conn, character_id)
        if not char:
            raise ValueError("Character not found")
        if char["gold"] < price:
            raise ValueError(f"Not enough gold. Need {price}, have {char['gold']}")

        # Deduct gold
        queries.update_character(conn, character_id, gold=char["gold"] - price)

        # Add item to inventory
        is_consumable = 1 if menu_item["type"] in ("food", "drink", "consumable") else 0
        queries.add_inventory_item(
            conn,
            character_id,
            item_name=menu_item["name"],
            item_type=menu_item["type"],
            category=menu_item.get("category", menu_item["type"]),
            quantity=1,
            consumable=is_consumable,
            description=menu_item.get("description", ""),
            sell_value=price // 2,
        )

        # Log transaction
        queries.log_transaction(
            conn, character_id, "purchase", item_name=item_name, amount=1, gold_change=-price
        )

    return {
        "item": item_name,
        "price": price,
        "gold_remaining": char["gold"] - price,
        "effect": menu_item.get("effect", ""),
    }
