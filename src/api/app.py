"""FastAPI application with initData auth middleware and routes."""

from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from fastapi.staticfiles import StaticFiles

from src.api.auth import validate_init_data
from src.config import settings

app = FastAPI(title="Telegram Inn RPG", version="0.1.0")


def get_telegram_user(x_telegram_init_data: str = Header(None)) -> dict:
    """Dependency that validates initData and returns the user dict."""
    if not x_telegram_init_data:
        raise HTTPException(status_code=401, detail="Missing Telegram initData")

    token = settings.bot_token
    if not token:
        raise HTTPException(status_code=500, detail="Bot token not configured")

    result = validate_init_data(x_telegram_init_data, token)
    if result is None:
        raise HTTPException(status_code=401, detail="Invalid or expired initData")

    user = result.get("user")
    if not user:
        raise HTTPException(status_code=401, detail="No user in initData")

    return user


@app.get("/health")
def health():
    return {"status": "ok"}


# Import and include route modules
from src.api.routes import (  # noqa: E402
    character,
    checks,
    encounter,
    equipment,
    inventory,
    npc,
    recap,
    rest,
    rumors,
    shop,
    skills,
    spells,
)

app.include_router(character.router, prefix="/api")
app.include_router(inventory.router, prefix="/api")
app.include_router(equipment.router, prefix="/api")
app.include_router(shop.router, prefix="/api")
app.include_router(rumors.router, prefix="/api")
app.include_router(npc.router, prefix="/api")
app.include_router(rest.router, prefix="/api")
app.include_router(skills.router, prefix="/api")
app.include_router(checks.router, prefix="/api")
app.include_router(spells.router, prefix="/api")
app.include_router(encounter.router, prefix="/api")
app.include_router(recap.router, prefix="/api")

# Mount Mini App static files for local dev (must be last — catch-all)
miniapp_path = Path(__file__).parent.parent / "miniapp"
if miniapp_path.exists():
    app.mount("/miniapp", StaticFiles(directory=str(miniapp_path), html=True), name="miniapp")
