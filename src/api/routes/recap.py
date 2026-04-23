"""Recap API route."""

from fastapi import APIRouter

from src.services.recap_service import generate_recap

router = APIRouter()


@router.get("/recap")
def get_recap():
    """Return formatted recap from event log."""
    return {"recap": generate_recap()}
