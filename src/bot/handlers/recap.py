"""Handler for /recap — recent event summary."""

from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

from src.services.recap_service import generate_recap


async def recap_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /recap — show recent events."""
    recap = generate_recap()
    await update.message.reply_text(recap, parse_mode="Markdown")


handler = CommandHandler("recap", recap_handler)
