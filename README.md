# Telegram Inn RPG

A Telegram-based RPG set in a single persistent inn. Players roleplay in a shared group chat while a bot acts as innkeeper, narrator, and referee. A Telegram Mini App provides a structured UI for character management.

## Architecture

| Component | Tech | Purpose |
|-----------|------|---------|
| Bot | python-telegram-bot 22.x | Group/private chat commands, inline keyboards |
| API | FastAPI + uvicorn | State mutations, Mini App backend, initData auth |
| Mini App | HTML/CSS/JS | Character sheet, inventory, actions (6 screens) |
| Database | SQLite (WAL mode) | All game state, append-only event log |

## Quick Start

```bash
# Install
pip install -e ".[dev]"

# Set up database
make init-db
make seed

# Run the bot (polling mode)
BOT_TOKEN=your_token make run-bot

# Run the API (for Mini App)
BOT_TOKEN=your_token make run-api
```

## Bot Commands

### Private Chat
| Command | Description |
|---------|-------------|
| `/start` | Register as a player |
| `/create` | Create a character (guided: name, archetype, description) |
| `/sheet` | Open the Mini App |
| `/inventory` | List your items |
| `/spells` | List your spells |

### Group Chat
| Command | Description |
|---------|-------------|
| `/join` | Announce your character at the inn |
| `/look` | Describe the inn, NPCs, crowd level |
| `/status` | Show HP, mana, gold, conditions |
| `/act` | Action menu (buy, rumors, rest, fight, cast) |
| `/roll <skill> [dc]` | Skill check (d20 + modifier vs DC) |
| `/rumors` | Listen for a rumor |
| `/rest` | Rest at the bar or rent a room |
| `/recap` | Summary of recent events |
| `/help` | Command reference |

## Character Archetypes

- **Warrior** — +2 STR, +1 CON. Starts with extra HP.
- **Mage** — +2 INT, +1 WIS. Starts with Spark and Minor Heal.
- **Rogue** — +2 DEX, +1 CHA. Starts with extra gold.
- **Cleric** — +2 WIS, +1 CON. Starts with Minor Heal.
- **Bard** — +2 CHA, +1 DEX. Starts with Charm.

## Game Systems

- **Shop** — Buy meals, drinks, and gear from the inn menu. Gold is deducted, items added to inventory.
- **Equipment** — Equip/unequip items to slots (main hand, off hand, head, chest, accessory).
- **Skill Checks** — d20 + skill modifier vs DC. Natural 20 = critical success, natural 1 = critical failure.
- **Spells** — Cast spells that cost mana. Effects include healing, damage, conditions, and utility.
- **Rest** — Bar rest (+5 HP, +3 mana, free) or room rest (full restore, 15 gold).
- **Rumors** — Hear public or private rumors from the rumor pool. Costs 2 gold. No duplicates.
- **NPC Conversation** — Talk to NPCs to raise disposition. At 70+ disposition, they reveal secrets.
- **Encounters** — Turn-based confrontations with attack, defend, flee, de-escalate, and cast actions.
- **Recap** — Chronological summary generated from the append-only event log.

## Project Structure

```
src/
  bot/           # Telegram bot handlers
  api/           # FastAPI routes and auth
  services/      # Business logic (no direct DB in handlers/routes)
  db/            # Schema, connection, queries
  miniapp/       # HTML/CSS/JS Mini App
  config.py      # Settings from env vars
seeds/           # JSON seed data (NPCs, items, spells, etc.)
scripts/         # seed.py
tests/           # 81 tests including AC-1 through AC-10
docs/            # Design docs and phased release plan
```

## Development

```bash
make test      # Run all 81 tests
make lint      # ruff check + format check
make format    # Auto-format with ruff
```

## Design Principles

- Backend is the sole authority for game state — no client-side trust.
- Freeform chat text never causes permanent state changes; mechanics require explicit structured actions.
- The inn is the entire world for MVP.
- NPC behavior is scripted/stateful, not generative AI.
- Event history is append-only.

## Requirements

- Python 3.12+
- A Telegram bot token from [@BotFather](https://t.me/BotFather)
