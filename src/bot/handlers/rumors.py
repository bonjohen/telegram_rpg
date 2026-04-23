"""Handler for /rumors — listen for rumors."""

from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

from src.services.character_service import get_character_for_telegram_user
from src.services.rumor_service import listen_for_rumor


async def rumors_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /rumors — listen for rumors in the inn."""
    character = get_character_for_telegram_user(update.effective_user.id)
    if not character:
        await update.message.reply_text("You need a character first! Use /start in private chat.")
        return

    result = listen_for_rumor(character["id"])

    if result["rumor"]:
        privacy = "🔒" if result.get("type") == "private" else "📢"
        await update.message.reply_text(
            f'👂 _{result["message"]}_\n\n{privacy} "{result["rumor"]}"',
            parse_mode="Markdown",
        )
    else:
        await update.message.reply_text(f"👂 {result['message']}")


handler = CommandHandler("rumors", rumors_handler)
