"""Handler for /inventory — compact text inventory list."""

from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

from src.db import queries
from src.db.connection import get_db
from src.services.character_service import get_character_for_telegram_user


async def inventory_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /inventory — show compact inventory list."""
    character = get_character_for_telegram_user(update.effective_user.id)
    if not character:
        await update.message.reply_text("You need a character first! Use /start in private chat.")
        return

    with get_db() as conn:
        items = queries.get_inventory(conn, character["id"])

    if not items:
        await update.message.reply_text("🎒 Your inventory is empty.")
        return

    lines = ["🎒 *Inventory:*"]
    for item in items:
        qty = f" x{item['quantity']}" if item["quantity"] > 1 else ""
        equip = " ⚔️" if item["equippable"] else ""
        lines.append(f"• {item['item_name']}{qty}{equip} — _{item['category']}_")

    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


handler = CommandHandler("inventory", inventory_handler)
