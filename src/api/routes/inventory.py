"""Inventory API routes."""

from fastapi import APIRouter, Depends, HTTPException

from src.api.app import get_telegram_user
from src.db import queries
from src.db.connection import get_db
from src.services.character_service import get_character_for_telegram_user

router = APIRouter()


@router.get("/inventory")
def get_inventory(user: dict = Depends(get_telegram_user)):
    """Return inventory items with category, quantity, equippable flag."""
    char = get_character_for_telegram_user(user["id"])
    if not char:
        raise HTTPException(status_code=404, detail="No character found")

    with get_db() as conn:
        items = queries.get_inventory(conn, char["id"])
    return {"items": items}
