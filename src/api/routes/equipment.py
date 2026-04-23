"""Equipment API routes — equip and unequip items."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from src.api.app import get_telegram_user
from src.services.character_service import get_character_for_telegram_user
from src.services.inventory_service import equip_item, unequip_item

router = APIRouter()


class EquipRequest(BaseModel):
    inventory_item_id: int


class UnequipRequest(BaseModel):
    slot: str


@router.post("/equip")
def equip(req: EquipRequest, user: dict = Depends(get_telegram_user)):
    """Equip an item from inventory."""
    char = get_character_for_telegram_user(user["id"])
    if not char:
        raise HTTPException(status_code=404, detail="No character found")

    try:
        result = equip_item(char["id"], req.inventory_item_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from None

    return result


@router.post("/unequip")
def unequip(req: UnequipRequest, user: dict = Depends(get_telegram_user)):
    """Unequip an item from a slot."""
    char = get_character_for_telegram_user(user["id"])
    if not char:
        raise HTTPException(status_code=404, detail="No character found")

    try:
        result = unequip_item(char["id"], req.slot)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from None

    return result
