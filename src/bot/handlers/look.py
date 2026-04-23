"""Handler for /look — describe the inn, NPCs, and current state."""

from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

from src.services.character_service import get_character_for_telegram_user
from src.services.inn_service import format_inn_description, get_inn_state, get_npcs_present


async def look_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /look — show inn description and who's present."""
    character = get_character_for_telegram_user(update.effective_user.id)
    if not character:
        await update.message.reply_text("You need a character first! Use /start in private chat.")
        return

    inn = get_inn_state()
    if not inn:
        await update.message.reply_text("The inn seems to not exist yet. Something is wrong.")
        return

    npcs = get_npcs_present()
    text = format_inn_description(inn, npcs)

    await update.message.reply_text(text, parse_mode="Markdown")


handler = CommandHandler("look", look_handler)
