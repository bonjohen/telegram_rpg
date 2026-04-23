"""Handler for /help — command reference."""

from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

HELP_TEXT = """\
*The Hearthstone Inn — Commands*

*Getting Started:*
/start — Begin (private chat)
/create — Create a character (private chat)
/join — Enter the inn (group chat)

*Information:*
/look — Survey the inn
/status — Your HP, mana, gold, conditions
/sheet — Open character sheet (Mini App)
/help — This message

*Actions:*
/act — Perform a structured action
/roll — Make a skill check
/inventory — View your items
/spells — View your spells
/rest — Rest and recover
/rumors — Listen for rumors
/recap — Recent event summary
"""


async def help_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(HELP_TEXT, parse_mode="Markdown")


handler = CommandHandler("help", help_handler)
