"""Handler for /status — show character HP, mana, gold, conditions."""

from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

from src.services.character_service import get_character_full


async def status_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /status — compact character status."""
    char = get_character_full(update.effective_user.id)
    if not char:
        await update.message.reply_text("You need a character first! Use /start in private chat.")
        return

    lines = []
    lines.append(f"⚔️ *{char['name']}* — {char['archetype'].capitalize()}")
    lines.append(f"❤️ HP: {char['hp']}/{char['max_hp']}")
    lines.append(f"🔮 Mana: {char['mana']}/{char['max_mana']}")
    lines.append(f"💰 Gold: {char['gold']}")

    if char["conditions"]:
        cond_names = ", ".join(c["condition_name"] for c in char["conditions"])
        lines.append(f"⚡ Conditions: {cond_names}")

    if char["equipped"]:
        equip_strs = [f"{e['slot']}: {e['item_name']}" for e in char["equipped"]]
        lines.append(f"🛡️ Equipped: {', '.join(equip_strs)}")

    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


handler = CommandHandler("status", status_handler)
