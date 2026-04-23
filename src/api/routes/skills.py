"""Skills API routes."""

from fastapi import APIRouter, Depends, HTTPException

from src.api.app import get_telegram_user
from src.db import queries
from src.db.connection import get_db
from src.services.character_service import get_character_for_telegram_user

router = APIRouter()


@router.get("/skills")
def get_skills(user: dict = Depends(get_telegram_user)):
    """Return character skills with modifiers."""
    char = get_character_for_telegram_user(user["id"])
    if not char:
        raise HTTPException(status_code=404, detail="No character found")
    with get_db() as conn:
        skills = queries.get_character_skills(conn, char["id"])
    return {"skills": skills}
