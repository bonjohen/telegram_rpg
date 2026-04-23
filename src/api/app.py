"""FastAPI application with health endpoint."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Telegram Inn RPG", version="0.1.0")


@app.get("/health")
def health():
    return {"status": "ok"}


# Mount Mini App static files for local dev
miniapp_path = Path(__file__).parent.parent / "miniapp"
if miniapp_path.exists():
    app.mount("/miniapp", StaticFiles(directory=str(miniapp_path), html=True), name="miniapp")
