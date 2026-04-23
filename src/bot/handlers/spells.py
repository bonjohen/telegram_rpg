"""Handler for /spells — compact spell list."""

from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

from src.db import queries
from src.db.connection import get_db
from src.services.character_service import get_character_for_telegram_user


async def spells_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /spells — show known spells."""
    character = get_character_for_telegram_user(update.effective_user.id)
    if not character:
        await update.message.reply_text("You need a character first! Use /start in private chat.")
        return

    with get_db() as conn:
        spells = queries.get_character_spells(conn, character["id"])

    if not spells:
        await update.message.reply_text("✨ You don't know any spells.")
        return

    lines = ["✨ *Spells:*"]
    for s in spells:
        lines.append(f"• *{s['name']}* — {s['mana_cost']} mana | {s['target_type']}")
        lines.append(f"  _{s['description']}_")

    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


handler = CommandHandler("spells", spells_handler)
