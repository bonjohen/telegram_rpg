"""Handler for /act — structured action picker via inline buttons."""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import CallbackQueryHandler, CommandHandler, ContextTypes

from src.services.character_service import get_character_for_telegram_user


async def act_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /act — show available actions."""
    character = get_character_for_telegram_user(update.effective_user.id)
    if not character:
        await update.message.reply_text("You need a character first! Use /start in private chat.")
        return

    keyboard = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("🍺 Buy Drink", callback_data="act_buy"),
                InlineKeyboardButton("🗣️ Talk to NPC", callback_data="act_talk"),
            ],
            [
                InlineKeyboardButton("👂 Rumors", callback_data="act_rumors"),
                InlineKeyboardButton("🛏️ Rest", callback_data="act_rest"),
            ],
            [
                InlineKeyboardButton("🎲 Roll Check", callback_data="act_roll"),
                InlineKeyboardButton("✨ Cast Spell", callback_data="act_cast"),
            ],
            [
                InlineKeyboardButton("📋 Open Sheet", callback_data="act_sheet"),
            ],
        ]
    )
    await update.message.reply_text("What would you like to do?", reply_markup=keyboard)


async def act_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle action button callbacks — redirect to appropriate commands."""
    query = update.callback_query
    await query.answer()

    action = query.data
    responses = {
        "act_buy": "Use /look to see the menu, or open the Mini App Actions tab to buy food and drink.",
        "act_talk": "Talk to an NPC by name. NPCs present can be seen with /look.",
        "act_rumors": "Use /rumors to listen for rumors in the inn.",
        "act_rest": "Use /rest to choose between resting by the hearth or renting a room.",
        "act_roll": "Use /roll <skill> [dc] to make a skill check.\nExample: /roll Perception 12",
        "act_cast": "Use the Mini App Spells tab or mention a spell by name.",
        "act_sheet": "Use /sheet to open your character sheet in the Mini App.",
    }

    await query.edit_message_text(responses.get(action, "Unknown action."))


command_handler = CommandHandler("act", act_handler)
callback_handler = CallbackQueryHandler(act_callback, pattern="^act_")
