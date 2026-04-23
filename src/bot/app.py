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

    # Register handlers
    from src.bot.handlers import (
        act,
        create_character,
        help,
        inventory,
        join,
        look,
        recap,
        rest,
        roll,
        rumors,
        sheet,
        spells,
        start,
        status,
    )

    # ConversationHandler must come before simple command handlers
    application.add_handler(create_character.handler)
    application.add_handler(start.handler)
    application.add_handler(join.handler)
    application.add_handler(look.handler)
    application.add_handler(status.handler)
    application.add_handler(sheet.handler)
    application.add_handler(help.handler)
    application.add_handler(rumors.handler)
    application.add_handler(rest.command_handler)
    application.add_handler(rest.callback_handler)
    application.add_handler(inventory.handler)
    application.add_handler(roll.handler)
    application.add_handler(spells.handler)
    application.add_handler(act.command_handler)
    application.add_handler(act.callback_handler)
    application.add_handler(recap.handler)

    logger.info("Bot application created with all handlers registered")
    return application


def main():
    app = create_bot_app()
    logger.info("Starting bot in polling mode...")
    app.run_polling()


if __name__ == "__main__":
    main()
