"""Rest API routes."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from src.api.app import get_telegram_user
from src.services.character_service import get_character_for_telegram_user
from src.services.rest_service import rest

router = APIRouter()


class RestRequest(BaseModel):
    rent_room: bool = False


@router.post("/rest")
def rest_action(req: RestRequest, user: dict = Depends(get_telegram_user)):
    """Rest and recover."""
    char = get_character_for_telegram_user(user["id"])
    if not char:
        raise HTTPException(status_code=404, detail="No character found")
    try:
        result = rest(char["id"], rent_room=req.rent_room)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from None
    return result
