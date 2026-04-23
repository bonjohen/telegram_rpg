"""Handler for /roll — skill check with d20."""

from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

from src.services.character_service import get_character_for_telegram_user
from src.services.check_service import resolve_check


async def roll_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /roll <skill> [dc] — resolve a skill check."""
    character = get_character_for_telegram_user(update.effective_user.id)
    if not character:
        await update.message.reply_text("You need a character first! Use /start in private chat.")
        return

    args = context.args or []
    if not args:
        await update.message.reply_text("Usage: /roll <skill> [dc]\nExample: /roll Perception 12")
        return

    skill_name = args[0]
    dc = 10
    if len(args) > 1:
        try:
            dc = int(args[1])
        except ValueError:
            await update.message.reply_text("DC must be a number.")
            return

    try:
        result = resolve_check(character["id"], skill_name, dc)
    except ValueError as e:
        await update.message.reply_text(f"❌ {e}")
        return

    # Format result
    crit_text = ""
    if result["critical"] == "critical_success":
        crit_text = " ⭐ *CRITICAL SUCCESS!*"
    elif result["critical"] == "critical_failure":
        crit_text = " 💀 *CRITICAL FAILURE!*"

    emoji = "✅" if result["success"] else "❌"
    await update.message.reply_text(
        f"🎲 *{result['character_name']}* rolls *{result['skill']}*\n\n"
        f"d20({result['roll']}) + {result['modifier']} = *{result['total']}* vs DC {result['dc']}\n"
        f"{emoji} {'Success' if result['success'] else 'Failure'}{crit_text}",
        parse_mode="Markdown",
    )


handler = CommandHandler("roll", roll_handler)
