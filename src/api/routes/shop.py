"""Shop API routes — menu and purchase."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from src.api.app import get_telegram_user
from src.services.character_service import get_character_for_telegram_user
from src.services.shop_service import buy_item, get_menu

router = APIRouter()


class BuyRequest(BaseModel):
    item_name: str


@router.get("/shop/menu")
def shop_menu():
    """Return inn food/drink/room menu."""
    return {"menu": get_menu()}


@router.post("/shop/buy")
def shop_buy(req: BuyRequest, user: dict = Depends(get_telegram_user)):
    """Purchase an item from the menu."""
    char = get_character_for_telegram_user(user["id"])
    if not char:
        raise HTTPException(status_code=404, detail="No character found")
    try:
        result = buy_item(char["id"], req.item_name)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from None
    return result
