"""ConversationHandler for character creation: name, archetype, description."""

from telegram import ReplyKeyboardMarkup, ReplyKeyboardRemove, Update
from telegram.ext import (
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

from src.services.character_service import (
    VALID_ARCHETYPES,
    create_character,
    get_character_for_telegram_user,
)

NAME, ARCHETYPE, DESCRIPTION = range(3)


async def create_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Entry point for /create — ask for character name."""
    if update.effective_chat.type != "private":
        await update.message.reply_text(
            "Character creation must be done in private chat with the bot."
        )
        return ConversationHandler.END

    existing = get_character_for_telegram_user(update.effective_user.id)
    if existing:
        await update.message.reply_text(
            f"You already have a character: *{existing['name']}*. "
            "Only one active character is allowed.",
            parse_mode="Markdown",
        )
        return ConversationHandler.END

    await update.message.reply_text(
        "Let's create your character!\n\nWhat is your character's *name*?",
        parse_mode="Markdown",
    )
    return NAME


async def receive_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Store name and ask for archetype."""
    name = update.message.text.strip()
    if len(name) < 2 or len(name) > 30:
        await update.message.reply_text("Name must be between 2 and 30 characters. Try again:")
        return NAME

    context.user_data["char_name"] = name

    keyboard = [[a.capitalize()] for a in VALID_ARCHETYPES]
    await update.message.reply_text(
        f"Great name, *{name}*! Now choose an archetype:",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True),
    )
    return ARCHETYPE


async def receive_archetype(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Store archetype and ask for description."""
    archetype = update.message.text.strip().lower()
    if archetype not in VALID_ARCHETYPES:
        await update.message.reply_text(
            f"Invalid archetype. Choose one of: {', '.join(a.capitalize() for a in VALID_ARCHETYPES)}"
        )
        return ARCHETYPE

    context.user_data["char_archetype"] = archetype

    await update.message.reply_text(
        "Describe your character's appearance in a sentence or two.\n"
        "(Or send /skip for a default description.)",
        reply_markup=ReplyKeyboardRemove(),
    )
    return DESCRIPTION


async def receive_description(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Store description and create the character."""
    description = update.message.text.strip()
    if description.startswith("/skip"):
        description = "A mysterious traveler with an unremarkable appearance."

    if len(description) > 200:
        description = description[:200]

    name = context.user_data["char_name"]
    archetype = context.user_data["char_archetype"]

    from src.services.character_service import create_player

    user = update.effective_user
    player = create_player(user.id, user.username, user.first_name)

    try:
        character = create_character(player["id"], name, archetype, description)
    except ValueError as e:
        await update.message.reply_text(str(e))
        return ConversationHandler.END

    await update.message.reply_text(
        f"✅ Character created!\n\n"
        f"*{character['name']}* the {character['archetype'].capitalize()}\n"
        f"_{description}_\n\n"
        f"HP: {character['hp']}/{character['max_hp']} | "
        f"Mana: {character['mana']}/{character['max_mana']} | "
        f"Gold: {character['gold']}\n\n"
        f"Now head to the group chat and use /join to enter the inn!",
        parse_mode="Markdown",
    )
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancel character creation."""
    await update.message.reply_text(
        "Character creation cancelled.", reply_markup=ReplyKeyboardRemove()
    )
    return ConversationHandler.END


handler = ConversationHandler(
    entry_points=[CommandHandler("create", create_start)],
    states={
        NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_name)],
        ARCHETYPE: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_archetype)],
        DESCRIPTION: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, receive_description),
            CommandHandler("skip", receive_description),
        ],
    },
    fallbacks=[CommandHandler("cancel", cancel)],
)
