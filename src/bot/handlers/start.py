"""Handler for /start — welcome message and character creation entry point."""

from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

from src.services.character_service import create_player, get_character_for_telegram_user


async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /start in private chat — welcome and check character status."""
    if update.effective_chat.type != "private":
        return

    user = update.effective_user
    create_player(user.id, user.username, user.first_name)
    character = get_character_for_telegram_user(user.id)

    if character:
        await update.message.reply_text(
            f"Welcome back! You already have a character: *{character['name']}* the {character['archetype']}.\n\n"
            f"Use /sheet to view your character, or /help for available commands.",
            parse_mode="Markdown",
        )
    else:
        await update.message.reply_text(
            "Welcome to *The Hearthstone Inn*! 🏠\n\n"
            "To begin your adventure, you'll need to create a character.\n"
            "Use /create to get started!",
            parse_mode="Markdown",
        )


handler = CommandHandler("start", start_handler)
