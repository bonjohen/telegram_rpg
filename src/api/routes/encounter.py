"""Encounter API routes."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from src.api.app import get_telegram_user
from src.services.character_service import get_character_for_telegram_user
from src.services.encounter_service import (
    create_encounter,
    get_encounter_status,
    resolve_encounter_action,
)

router = APIRouter()


class StartEncounterRequest(BaseModel):
    description: str = ""


class EncounterActRequest(BaseModel):
    action: str


@router.post("/encounter/start")
def start_encounter(req: StartEncounterRequest, user: dict = Depends(get_telegram_user)):
    """Start a new encounter."""
    char = get_character_for_telegram_user(user["id"])
    if not char:
        raise HTTPException(status_code=404, detail="No character found")
    try:
        result = create_encounter(char["id"], req.description)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from None
    return result


@router.post("/encounter/act")
def encounter_act(req: EncounterActRequest, user: dict = Depends(get_telegram_user)):
    """Take an action in the active encounter."""
    char = get_character_for_telegram_user(user["id"])
    if not char:
        raise HTTPException(status_code=404, detail="No character found")
    try:
        result = resolve_encounter_action(char["id"], req.action)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from None
    return result


@router.get("/encounter/status")
def encounter_status():
    """Get current encounter state."""
    status = get_encounter_status()
    if not status:
        return {"status": "none", "message": "No active encounter"}
    return status
