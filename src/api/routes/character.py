"""Character API routes."""

from fastapi import APIRouter, Depends

from src.api.app import get_telegram_user
from src.services.character_service import get_character_full

router = APIRouter()


@router.get("/character/me")
def get_my_character(user: dict = Depends(get_telegram_user)):
    """Return full character state for the authenticated user."""
    char = get_character_full(user["id"])
    if not char:
        return {"error": "No character found"}, 404
    return char
