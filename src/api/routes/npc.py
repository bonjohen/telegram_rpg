"""NPC API routes."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from src.api.app import get_telegram_user
from src.services.character_service import get_character_for_telegram_user
from src.services.npc_service import talk_to_npc

router = APIRouter()


class TalkRequest(BaseModel):
    npc_name: str


@router.post("/npc/talk")
def npc_talk(req: TalkRequest, user: dict = Depends(get_telegram_user)):
    """Talk to an NPC."""
    char = get_character_for_telegram_user(user["id"])
    if not char:
        raise HTTPException(status_code=404, detail="No character found")
    try:
        result = talk_to_npc(char["id"], req.npc_name)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from None
    return result
