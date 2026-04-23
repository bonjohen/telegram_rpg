"""Spells API routes."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from src.api.app import get_telegram_user
from src.db import queries
from src.db.connection import get_db
from src.services.character_service import get_character_for_telegram_user
from src.services.spell_service import cast_spell

router = APIRouter()


@router.get("/spells")
def get_spells(user: dict = Depends(get_telegram_user)):
    """Return character spells with cost, charges, cooldown, availability."""
    char = get_character_for_telegram_user(user["id"])
    if not char:
        raise HTTPException(status_code=404, detail="No character found")
    with get_db() as conn:
        spells = queries.get_character_spells(conn, char["id"])
    return {"spells": spells}


class CastRequest(BaseModel):
    spell_name: str
    target_id: int | None = None


@router.post("/cast")
def cast(req: CastRequest, user: dict = Depends(get_telegram_user)):
    """Cast a spell."""
    char = get_character_for_telegram_user(user["id"])
    if not char:
        raise HTTPException(status_code=404, detail="No character found")
    try:
        result = cast_spell(char["id"], req.spell_name, req.target_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from None
    return result
