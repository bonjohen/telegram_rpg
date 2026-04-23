"""Handler for /join — enter the inn from group chat."""

from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

from src.services.character_service import get_character_for_telegram_user
from src.services.event_service import log_event


async def join_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /join in group chat — announce character arrival."""
    if update.effective_chat.type == "private":
        await update.message.reply_text("Use /join in the group chat to enter the inn.")
        return

    character = get_character_for_telegram_user(update.effective_user.id)
    if not character:
        await update.message.reply_text(
            "You don't have a character yet! Start a private chat with me and use /start to create one."
        )
        return

    log_event("join", actor_id=character["id"], detail=f"{character['name']} entered the inn")

    await update.message.reply_text(
        f"🚪 *{character['name']}* the {character['archetype'].capitalize()} pushes open the door "
        f"and steps into The Hearthstone Inn.\n\n"
        f"_{character['description']}_\n\n"
        f"Use /look to survey the room, or /help for available commands.",
        parse_mode="Markdown",
    )


handler = CommandHandler("join", join_handler)
