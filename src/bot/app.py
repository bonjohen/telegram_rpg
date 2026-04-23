"""Telegram bot application entry point."""

import logging

from telegram.ext import ApplicationBuilder

from src.config import settings

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)


def create_bot_app():
    """Build and return a configured PTB Application."""
    if not settings.bot_token:
        raise RuntimeError("BOT_TOKEN not set — cannot start bot")

    application = ApplicationBuilder().token(settings.bot_token).build()

    # Handlers will be registered here in Phase 1
    logger.info("Bot application created, ready to start polling")
    return application


def main():
    app = create_bot_app()
    logger.info("Starting bot in polling mode...")
    app.run_polling()


if __name__ == "__main__":
    main()
