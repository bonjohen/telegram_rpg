"""Inventory and equipment service with validation."""

from src.db import queries
from src.db.connection import get_db

VALID_SLOTS = {"main_hand", "off_hand", "armor", "accessory"}


def equip_item(character_id: int, inventory_item_id: int) -> dict:
    """Equip an item. Validates ownership, equippable, and slot."""
    with get_db() as conn:
        item = queries.get_inventory_item(conn, inventory_item_id)
        if not item:
            raise ValueError("Item not found")
        if item["character_id"] != character_id:
            raise ValueError("You don't own this item")
        if not item["equippable"]:
            raise ValueError("This item cannot be equipped")

        slot = item["slot"]
        if not slot or slot not in VALID_SLOTS:
            raise ValueError(f"Invalid equipment slot: {slot}")

        queries.equip_item(conn, character_id, inventory_item_id, slot)
        equipped = queries.get_equipped_items(conn, character_id)

    return {"equipped": equipped, "slot": slot, "item_name": item["item_name"]}


def unequip_item(character_id: int, slot: str) -> dict:
    """Unequip an item from a slot."""
    if slot not in VALID_SLOTS:
        raise ValueError(f"Invalid slot: {slot}")

    with get_db() as conn:
        equipped = queries.get_equipped_items(conn, character_id)
        current = [e for e in equipped if e["slot"] == slot]
        if not current:
            raise ValueError(f"Nothing equipped in {slot}")

        queries.unequip_item(conn, character_id, slot)
        equipped = queries.get_equipped_items(conn, character_id)

    return {"equipped": equipped, "slot": slot, "unequipped": current[0]["item_name"]}
