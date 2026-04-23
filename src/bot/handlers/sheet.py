"""Handler for /sheet — sends Mini App launch button."""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import CommandHandler, ContextTypes

from src.config import settings
from src.services.character_service import get_character_for_telegram_user


async def sheet_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /sheet — send Mini App launch button."""
    character = get_character_for_telegram_user(update.effective_user.id)
    if not character:
        await update.message.reply_text("You need a character first! Use /start in private chat.")
        return

    webapp_url = settings.webapp_url
    keyboard = InlineKeyboardMarkup(
        [[InlineKeyboardButton("📋 Open Character Sheet", web_app={"url": webapp_url})]]
    )

    await update.message.reply_text(
        f"*{character['name']}*'s character sheet:",
        parse_mode="Markdown",
        reply_markup=keyboard,
    )


handler = CommandHandler("sheet", sheet_handler)
