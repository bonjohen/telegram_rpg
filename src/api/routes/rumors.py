"""Rumors API routes."""

from fastapi import APIRouter, Depends, HTTPException

from src.api.app import get_telegram_user
from src.services.character_service import get_character_for_telegram_user
from src.services.rumor_service import listen_for_rumor

router = APIRouter()


@router.post("/rumors/listen")
def listen_rumors(user: dict = Depends(get_telegram_user)):
    """Listen for rumors in the inn."""
    char = get_character_for_telegram_user(user["id"])
    if not char:
        raise HTTPException(status_code=404, detail="No character found")
    return listen_for_rumor(char["id"])
