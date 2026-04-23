"""Handler for /rest — rest and recover."""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import CallbackQueryHandler, CommandHandler, ContextTypes

from src.services.character_service import get_character_for_telegram_user
from src.services.rest_service import rest


async def rest_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /rest — offer rest options."""
    character = get_character_for_telegram_user(update.effective_user.id)
    if not character:
        await update.message.reply_text("You need a character first! Use /start in private chat.")
        return

    keyboard = InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🪑 Rest by the hearth (free)", callback_data="rest_bar")],
            [InlineKeyboardButton("🛏️ Rent a room (15 gold)", callback_data="rest_room")],
        ]
    )
    await update.message.reply_text("How would you like to rest?", reply_markup=keyboard)


async def rest_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle rest button callbacks."""
    query = update.callback_query
    await query.answer()

    character = get_character_for_telegram_user(update.effective_user.id)
    if not character:
        await query.edit_message_text("No character found.")
        return

    rent_room = query.data == "rest_room"

    try:
        result = rest(character["id"], rent_room=rent_room)
    except ValueError as e:
        await query.edit_message_text(f"❌ {e}")
        return

    if result["type"] == "full_rest":
        await query.edit_message_text(
            f"🛏️ You retire to a quiet room upstairs.\n\n"
            f"❤️ HP fully restored (+{result['hp_restored']})\n"
            f"🔮 Mana fully restored (+{result['mana_restored']})\n"
            f"💰 Gold: {result['gold']} (-{result['gold_spent']})\n"
            f"All conditions cleared."
        )
    else:
        await query.edit_message_text(
            f"🪑 You find a quiet spot by the hearth and close your eyes.\n\n"
            f"❤️ HP +{result['hp_restored']} → {result['hp']}\n"
            f"🔮 Mana +{result['mana_restored']} → {result['mana']}"
        )


command_handler = CommandHandler("rest", rest_handler)
callback_handler = CallbackQueryHandler(rest_callback, pattern="^rest_")
