"""Skill check API routes."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from src.api.app import get_telegram_user
from src.services.character_service import get_character_for_telegram_user
from src.services.check_service import resolve_check

router = APIRouter()


class RollRequest(BaseModel):
    skill_name: str
    dc: int = 10


@router.post("/roll")
def roll_check(req: RollRequest, user: dict = Depends(get_telegram_user)):
    """Resolve a skill check."""
    char = get_character_for_telegram_user(user["id"])
    if not char:
        raise HTTPException(status_code=404, detail="No character found")
    try:
        result = resolve_check(char["id"], req.skill_name, req.dc)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from None
    return result
