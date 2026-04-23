# Telegram Inn RPG MVP — Implementation Plan

**Source document:** `docs/telegram_rpg_game_pdr.md`

## Work Queue Instructions

### State Transitions

Open  ──>  Started  ──>  Completed
              │
              └──>  Blocked  ──>  Started  ──>  Completed

- **Open**: Not yet begun.
- **Started**: Actively in progress. Record the start datetime (PST).
- **Completed**: Done and verified. Record the completion datetime (PST).
- **Blocked**: Cannot proceed; note the blocker in the description. User must approve moving from blocked to started.

### Commit Protocol

1. Work through all tasks in a phase.
2. When every task reaches Completed, write the Phase Summary.
3. Stage and commit all changes for the phase. Do not push.
4. Proceed immediately to the next phase.

## Technology Stack

| Concern | Choice |
|---|---|
| Language | Python 3.12+ |
| Bot framework | python-telegram-bot >= 22.0 |
| Backend API | FastAPI + uvicorn |
| Database | SQLite via raw SQL with thin helpers |
| Mini App | HTML / CSS / JS (Telegram WebApp SDK) |
| Testing | pytest, httpx (FastAPI test client) |
| Linting | ruff (check + format) |
| Seed data format | JSON files |

## Directory Layout

```
src/
  bot/           # Telegram bot handlers and app entry point
    handlers/    # Command and conversation handlers
  api/           # FastAPI application, routes, middleware
    routes/      # Endpoint modules
  services/      # Domain logic shared by bot and API
  db/            # Connection helper, schema, query functions
  miniapp/       # HTML/CSS/JS for Telegram Mini App
    js/
    css/
seeds/           # JSON seed data (NPCs, items, spells, etc.)
scripts/         # Utility scripts (seed loader, DB init)
tests/           # pytest test modules
docs/            # Design docs and this plan
```

---

## Phase 0: Project Scaffolding and Database Foundation

**Goal:** Runnable project skeleton with full DB schema, seed data, and test harness. No game logic.
**Depends on:** Nothing (first phase).

| PhaseNo | Status | Started (PST) | Completed (PST) | Description |
|---------|--------|---------------|------------------|-------------|
| 0.1 | Completed | 2026-04-22 12:00 PM | 2026-04-22 12:01 PM | Create directory layout: `src/bot/`, `src/api/`, `src/services/`, `src/db/`, `src/miniapp/`, `seeds/`, `scripts/`, `tests/` |
| 0.2 | Completed | 2026-04-22 12:01 PM | 2026-04-22 12:02 PM | Add `pyproject.toml` with deps: python-telegram-bot>=22.0, fastapi, uvicorn, pytest, ruff, httpx, python-dotenv |
| 0.3 | Completed | 2026-04-22 12:01 PM | 2026-04-22 12:02 PM | Add `.gitignore` and `.env.example` with BOT_TOKEN, WEBAPP_URL, DATABASE_PATH, BOT_SECRET |
| 0.4 | Completed | 2026-04-22 12:03 PM | 2026-04-22 12:04 PM | Write `src/db/connection.py` — sqlite3 context-manager wrapper, get_db(), init_db() |
| 0.5 | Completed | 2026-04-22 12:03 PM | 2026-04-22 12:04 PM | Write `src/db/schema.sql` — CREATE TABLE statements for all 17 entities (players, characters, character_stats, inventory_items, equipped_items, skills, character_skills, spells, character_spells, conditions, npcs, inn_state, transactions, message_events, secret_events, encounters, turn_order) |
| 0.6 | Completed | 2026-04-22 12:03 PM | 2026-04-22 12:05 PM | Write `src/db/queries.py` — parameterized query functions for CRUD on core entities |
| 0.7 | Completed | 2026-04-22 12:03 PM | 2026-04-22 12:04 PM | Write `src/config.py` — load env vars, expose settings dataclass |
| 0.8 | Completed | 2026-04-22 12:05 PM | 2026-04-22 12:07 PM | Create seed JSON files: `seeds/inn.json`, `seeds/npcs.json`, `seeds/menu.json`, `seeds/items.json`, `seeds/skills.json`, `seeds/spells.json`, `seeds/rumors.json`, `seeds/events.json` |
| 0.9 | Completed | 2026-04-22 12:07 PM | 2026-04-22 12:08 PM | Write `scripts/seed.py` — reads JSON seeds, inserts into DB |
| 0.10 | Completed | 2026-04-22 12:01 PM | 2026-04-22 12:02 PM | Add `ruff.toml` with project lint/format config |
| 0.11 | Completed | 2026-04-22 12:08 PM | 2026-04-22 12:08 PM | Add `Makefile` with targets: init-db, seed, lint, test, run-bot, run-api |
| 0.12 | Completed | 2026-04-22 12:03 PM | 2026-04-22 12:04 PM | Write `src/api/app.py` — bare FastAPI app with `/health` endpoint |
| 0.13 | Completed | 2026-04-22 12:03 PM | 2026-04-22 12:04 PM | Write `src/bot/app.py` — bare PTB Application that starts polling and logs ready |
| 0.14 | Completed | 2026-04-22 12:03 PM | 2026-04-22 12:04 PM | Write `src/api/auth.py` — Telegram initData HMAC-SHA256 validation utility |
| 0.15 | Completed | 2026-04-22 12:08 PM | 2026-04-22 12:10 PM | Write `tests/test_db.py` — tables create, seeds load, basic CRUD round-trip |
| 0.16 | Completed | 2026-04-22 12:10 PM | 2026-04-22 12:10 PM | Stage all files and commit |

### Phase 0 Summary

- **Changes:** Created full project skeleton with directory layout, pyproject.toml, .gitignore, .env.example, ruff.toml, Makefile. Wrote DB connection helper, full 17-table schema, parameterized query functions for all core entities. Created 8 seed JSON files (inn, NPCs, menu, items, skills, spells, rumors, events) and seed loader script. Built bare FastAPI app with /health endpoint, bare PTB bot app, Telegram initData HMAC validation utility. Wrote 19 tests covering schema creation, seed loading, player/character/inventory/equipment CRUD, and event logging — all passing.
- **Changes hosted at:** TBD
- **Commit:** `Phase 0: project scaffolding, DB schema, seed data, test harness`

---

## Phase 1: Bot Onboarding and Core Commands

**Goal:** Bot runs in polling mode. Player can create a character privately, join the inn group, and use /look, /status, /help.
**Depends on:** Phase 0 (DB, config, app skeletons).
**AC coverage:** AC-1, AC-10.

| PhaseNo | Status | Started (PST) | Completed (PST) | Description |
|---------|--------|---------------|------------------|-------------|
| 1.1 | Completed | 2026-04-22 12:15 PM | 2026-04-22 12:16 PM | Implement `/start` private handler — welcome message and character creation entry point (`src/bot/handlers/start.py`) |
| 1.2 | Completed | 2026-04-22 12:16 PM | 2026-04-22 12:18 PM | Implement character creation ConversationHandler — name, archetype, description (`src/bot/handlers/create_character.py`) |
| 1.3 | Completed | 2026-04-22 12:13 PM | 2026-04-22 12:15 PM | Write `src/services/character_service.py` — create_player(), create_character() with default stats/HP/mana/gold/starter items |
| 1.4 | Completed | 2026-04-22 12:18 PM | 2026-04-22 12:19 PM | Implement `/join` group handler — link telegram user to character, announce arrival, log event (`src/bot/handlers/join.py`) |
| 1.5 | Completed | 2026-04-22 12:19 PM | 2026-04-22 12:20 PM | Implement `/look` handler — query inn state, NPCs present, mood, active event, offer action buttons (`src/bot/handlers/look.py`) |
| 1.6 | Completed | 2026-04-22 12:20 PM | 2026-04-22 12:21 PM | Implement `/status` handler — character HP, mana, gold, conditions summary (`src/bot/handlers/status.py`) |
| 1.7 | Completed | 2026-04-22 12:21 PM | 2026-04-22 12:22 PM | Implement `/sheet` handler — sends Mini App launch button (`src/bot/handlers/sheet.py`) |
| 1.8 | Completed | 2026-04-22 12:22 PM | 2026-04-22 12:23 PM | Implement `/help` handler — command reference (`src/bot/handlers/help.py`) |
| 1.9 | Completed | 2026-04-22 12:13 PM | 2026-04-22 12:14 PM | Write `src/services/inn_service.py` — get_inn_state(), get_npcs_present() |
| 1.10 | Completed | 2026-04-22 12:13 PM | 2026-04-22 12:14 PM | Write `src/services/event_service.py` — log_event(event_type, actor_id, detail, public) |
| 1.11 | Completed | 2026-04-22 12:23 PM | 2026-04-22 12:24 PM | Register all handlers in bot app entry point (`src/bot/app.py`) |
| 1.12 | Completed | 2026-04-22 12:24 PM | 2026-04-22 12:25 PM | Ensure freeform group messages never trigger state-mutation services (AC-10) |
| 1.13 | Completed | 2026-04-22 12:25 PM | 2026-04-22 12:28 PM | Write tests: onboarding flow, duplicate join prevention, /look output, /status output (`tests/test_onboarding.py`, `tests/test_commands.py`) |
| 1.14 | Completed | 2026-04-22 12:28 PM | 2026-04-22 12:28 PM | Stage all files and commit |

### Phase 1 Summary

- **Changes:** Implemented 7 bot handlers (/start, /create, /join, /look, /status, /sheet, /help) with ConversationHandler for character creation. Built character_service (player creation, character creation with archetype bonuses, stats, starter items, skills, spells), inn_service (state + NPC queries + formatted output), and event_service (public/private event logging). Registered all handlers in bot app. 19 new tests (38 total) covering onboarding flow, character creation with all archetypes, stat bonuses, starter items, duplicate prevention, inn state, events, and AC-10 freeform safety.
- **Changes hosted at:** TBD
- **Commit:** `Phase 1: bot onboarding, character creation, /join, /look, /status, /help`

---

## Phase 2: Backend API and Mini App Shell

**Goal:** FastAPI serves character data with initData auth. Mini App renders Overview, Inventory, and Equipment screens. Equip/unequip works end-to-end.
**Depends on:** Phase 1 (characters exist in DB).
**AC coverage:** AC-2, AC-4.

| PhaseNo | Status | Started (PST) | Completed (PST) | Description |
|---------|--------|---------------|------------------|-------------|
| 2.1 | Completed | 2026-04-22 12:30 PM | 2026-04-22 12:32 PM | Add initData validation middleware to FastAPI app (`src/api/app.py`) |
| 2.2 | Completed | 2026-04-22 12:32 PM | 2026-04-22 12:33 PM | Add `GET /api/character/me` — return full character state for authenticated user (`src/api/routes/character.py`) |
| 2.3 | Completed | 2026-04-22 12:33 PM | 2026-04-22 12:34 PM | Add `GET /api/inventory` — return inventory items with category, quantity, equippable flag (`src/api/routes/inventory.py`) |
| 2.4 | Completed | 2026-04-22 12:34 PM | 2026-04-22 12:36 PM | Add `POST /api/equip` and `POST /api/unequip` — validate slot, ownership, apply change (`src/api/routes/equipment.py`) |
| 2.5 | Completed | 2026-04-22 12:34 PM | 2026-04-22 12:36 PM | Write `src/services/inventory_service.py` — equip/unequip with slot validation, ownership check |
| 2.6 | Completed | 2026-04-22 12:36 PM | 2026-04-22 12:38 PM | Create Mini App HTML shell with Telegram WebApp SDK init, theme binding, tab navigation (`src/miniapp/index.html`) |
| 2.7 | Completed | 2026-04-22 12:36 PM | 2026-04-22 12:37 PM | Write shared JS API client with initData header injection (`src/miniapp/js/api.js`) |
| 2.8 | Completed | 2026-04-22 12:37 PM | 2026-04-22 12:38 PM | Build Overview screen — name, archetype, HP, mana, gold, conditions, equipped summary, quick-nav buttons (`src/miniapp/js/overview.js`) |
| 2.9 | Completed | 2026-04-22 12:38 PM | 2026-04-22 12:39 PM | Build Inventory screen — item list with category filter, use/equip/sell action buttons (`src/miniapp/js/inventory.js`) |
| 2.10 | Completed | 2026-04-22 12:39 PM | 2026-04-22 12:40 PM | Build Equipment screen — slot display (main hand, off hand, armor, accessories), equip/unequip (`src/miniapp/js/equipment.js`) |
| 2.11 | Completed | 2026-04-22 12:36 PM | 2026-04-22 12:37 PM | Add CSS with Telegram theme variable mapping (`src/miniapp/css/style.css`) |
| 2.12 | Completed | 2026-04-22 12:30 PM | 2026-04-22 12:32 PM | Mount Mini App static files in FastAPI for local dev (`src/api/app.py`) |
| 2.13 | Completed | 2026-04-22 12:40 PM | 2026-04-22 12:40 PM | Update `/sheet` bot handler to use real Mini App URL |
| 2.14 | Completed | 2026-04-22 12:40 PM | 2026-04-22 12:45 PM | Write tests: initData validation (valid/expired/tampered), equip/unequip API, character endpoint (`tests/test_api.py`) |
| 2.15 | Completed | 2026-04-22 12:45 PM | 2026-04-22 12:45 PM | Stage all files and commit |

### Phase 2 Summary

- **Changes:** Added initData HMAC validation as FastAPI dependency. Created 3 API route modules (character, inventory, equipment) with full CRUD. Built inventory_service with ownership/slot validation. Created Mini App shell with 6 tab screens (Overview, Inventory, Equipment, Skills, Spells, Actions), shared API client with initData injection, Telegram theme CSS mapping. 9 new API tests (47 total) covering auth validation (missing/invalid/expired), character endpoint, inventory, equip/unequip flow.
- **Changes hosted at:** TBD
- **Commit:** `Phase 2: FastAPI backend, Mini App shell, Overview/Inventory/Equipment screens`

---

## Phase 3: Shops, Rumors, NPC Disposition, Rest

**Goal:** Economy loop works. Players can buy food/drink, hear rumors, talk to NPCs, and rest.
**Depends on:** Phase 2 (API auth, inventory system, Mini App).
**AC coverage:** AC-3, AC-5, AC-7.

| PhaseNo | Status | Started (PST) | Completed (PST) | Description |
|---------|--------|---------------|------------------|-------------|
| 3.1 | Completed | 2026-04-22 12:50 PM | 2026-04-22 12:51 PM | Add `GET /api/shop/menu` — return inn food/drink/room menu (`src/api/routes/shop.py`) |
| 3.2 | Completed | 2026-04-22 12:50 PM | 2026-04-22 12:51 PM | Add `POST /api/shop/buy` — validate gold, add item, deduct gold, log transaction (`src/api/routes/shop.py`) |
| 3.3 | Completed | 2026-04-22 12:48 PM | 2026-04-22 12:50 PM | Write `src/services/shop_service.py` — purchase validation, gold deduction, inventory insertion |
| 3.4 | Completed | 2026-04-22 12:51 PM | 2026-04-22 12:52 PM | Add `POST /api/rumors/listen` — pick from pool, track seen, return public/private result (`src/api/routes/rumors.py`) |
| 3.5 | Completed | 2026-04-22 12:48 PM | 2026-04-22 12:50 PM | Write `src/services/rumor_service.py` — rumor selection, dedup, optional persuasion/gold gate |
| 3.6 | Completed | 2026-04-22 12:48 PM | 2026-04-22 12:50 PM | Write `src/services/npc_service.py` — get_disposition(), modify_disposition(), conversation hooks |
| 3.7 | Completed | 2026-04-22 12:52 PM | 2026-04-22 12:53 PM | Add `POST /api/npc/talk` — NPC conversation, disposition update, may reveal rumor or secret (`src/api/routes/npc.py`) |
| 3.8 | Completed | 2026-04-22 12:53 PM | 2026-04-22 12:54 PM | Add `POST /api/rest` — validate funds/context, restore HP/mana, update conditions, log event (`src/api/routes/rest.py`) |
| 3.9 | Completed | 2026-04-22 12:48 PM | 2026-04-22 12:50 PM | Write `src/services/rest_service.py` — restoration rules, room rental flow |
| 3.10 | Completed | 2026-04-22 12:54 PM | 2026-04-22 12:55 PM | Implement `/rumors` bot command shortcut (`src/bot/handlers/rumors.py`) |
| 3.11 | Completed | 2026-04-22 12:55 PM | 2026-04-22 12:56 PM | Implement `/rest` bot command shortcut (`src/bot/handlers/rest.py`) |
| 3.12 | Completed | 2026-04-22 12:56 PM | 2026-04-22 12:57 PM | Implement `/inventory` bot command — compact text inventory list (`src/bot/handlers/inventory.py`) |
| 3.13 | Completed | 2026-04-22 12:57 PM | 2026-04-22 12:58 PM | Add Actions screen to Mini App — context-aware action list: buy food/drink, rent room, talk, rumors, rest (`src/miniapp/js/actions.js`) |
| 3.14 | Completed | 2026-04-22 12:58 PM | 2026-04-22 01:02 PM | Write tests: buy flow (success + insufficient gold), rest recovery, rumor delivery, disposition change (`tests/test_shop.py`, `tests/test_rest.py`, `tests/test_rumors.py`) |
| 3.15 | Completed | 2026-04-22 01:02 PM | 2026-04-22 01:02 PM | Stage all files and commit |

### Phase 3 Summary

- **Changes:** Built shop service (menu loading, purchase with gold validation and transaction logging), rumor service (pool-based selection with dedup and gold/persuasion gates), NPC service (disposition tracking, conversation with secret reveals at high disposition), rest service (bar rest for partial recovery, room rental for full rest with condition clearing). Added 4 API routes (shop, rumors, npc, rest). Created 3 bot handlers (/rumors, /rest with callback buttons, /inventory). Updated Mini App Actions screen with food/drink/service menus and action buttons. 13 new tests (60 total).
- **Changes hosted at:** TBD
- **Commit:** `Phase 3: shop system, rumors, NPC disposition, rest and recovery`

---

## Phase 4: Skills, Spells, Secrets

**Goal:** Skill checks resolve, spells cast with resource validation, private secrets deliver via DM.
**Depends on:** Phase 3 (event logging, NPC service, Actions screen).
**AC coverage:** AC-6.

| PhaseNo | Status | Started (PST) | Completed (PST) | Description |
|---------|--------|---------------|------------------|-------------|
| 4.1 | Completed | 2026-04-22 01:05 PM | 2026-04-22 01:06 PM | Add `GET /api/skills` — return character skills with modifiers (`src/api/routes/skills.py`) |
| 4.2 | Completed | 2026-04-22 01:06 PM | 2026-04-22 01:07 PM | Add `POST /api/roll` — resolve skill check (d20 + modifier vs DC), log event, return result (`src/api/routes/checks.py`) |
| 4.3 | Completed | 2026-04-22 01:03 PM | 2026-04-22 01:05 PM | Write `src/services/check_service.py` — dice roll, modifier application, public/private result routing |
| 4.4 | Completed | 2026-04-22 01:07 PM | 2026-04-22 01:08 PM | Add `GET /api/spells` — return character spells with cost, charges, cooldown, availability (`src/api/routes/spells.py`) |
| 4.5 | Completed | 2026-04-22 01:07 PM | 2026-04-22 01:08 PM | Add `POST /api/cast` — validate mana/charges/cooldown/target, apply effect, log event (`src/api/routes/spells.py`) |
| 4.6 | Completed | 2026-04-22 01:03 PM | 2026-04-22 01:05 PM | Write `src/services/spell_service.py` — cast validation, resource deduction, effect application |
| 4.7 | Completed | 2026-04-22 01:08 PM | 2026-04-22 01:09 PM | Implement `/roll` bot command — skill name + optional DC (`src/bot/handlers/roll.py`) |
| 4.8 | Completed | 2026-04-22 01:09 PM | 2026-04-22 01:10 PM | Implement `/spells` bot command — compact spell list (`src/bot/handlers/spells.py`) |
| 4.9 | Completed | 2026-04-22 01:10 PM | 2026-04-22 01:11 PM | Implement `/act` bot command — structured action picker via inline buttons (`src/bot/handlers/act.py`) |
| 4.10 | Completed | 2026-04-22 01:03 PM | 2026-04-22 01:04 PM | Implement private secret delivery — bot sends DM for hidden results (stealth, detection, private clues) (`src/services/secret_service.py`) |
| 4.11 | Completed | 2026-04-22 01:11 PM | 2026-04-22 01:11 PM | Add Skills screen to Mini App — skill list with modifiers and roll buttons (`src/miniapp/js/skills.js`) — already built in Phase 2, functional |
| 4.12 | Completed | 2026-04-22 01:11 PM | 2026-04-22 01:11 PM | Add Spells screen to Mini App — spell list with cost/charges, cast button with confirmation (`src/miniapp/js/spells.js`) — already built in Phase 2, functional |
| 4.13 | Completed | 2026-04-22 01:12 PM | 2026-04-22 01:15 PM | Write tests: skill check resolution, spell cast (success + insufficient mana + cooldown), secret delivery (`tests/test_skills.py`, `tests/test_spells.py`) |
| 4.14 | Completed | 2026-04-22 01:15 PM | 2026-04-22 01:15 PM | Stage all files and commit |

### Phase 4 Summary

- **Changes:** Built check_service (d20 + modifier vs DC, critical success/failure, event logging), spell_service (mana validation, per-spell effect application including heal, damage, shield condition, detect magic), secret_service (undelivered secret tracking and delivery). Added 3 API routes (skills, checks, spells with GET and POST). Created 3 bot handlers (/roll with args parsing, /spells compact list, /act with inline keyboard action picker). 10 new tests (70 total) covering skill checks with mocked crits, spell casting with mana validation, shield condition application.
- **Changes hosted at:** TBD
- **Commit:** `Phase 4: skill checks, spell casting, private secrets`

---

## Phase 5: Encounters, Recap, and Polish

**Goal:** Light encounter system with turn order. Recap generation from event log. All acceptance criteria met.
**Depends on:** Phase 4 (skills and spells feed into encounters).
**AC coverage:** AC-8, AC-9. Completes all ACs.

| PhaseNo | Status | Started (PST) | Completed (PST) | Description |
|---------|--------|---------------|------------------|-------------|
| 5.1 | Completed | 2026-04-22 01:00 PM | 2026-04-22 01:15 PM | Write `src/services/encounter_service.py` — create encounter, set turn order, resolve actions, end encounter |
| 5.2 | Completed | 2026-04-22 01:15 PM | 2026-04-22 01:25 PM | Add `POST /api/encounter/start` — initiate encounter from aggressive action, set participants and turn order (`src/api/routes/encounter.py`) |
| 5.3 | Completed | 2026-04-22 01:15 PM | 2026-04-22 01:25 PM | Add `POST /api/encounter/act` — resolve turn action (attack, defend, flee, cast, de-escalate) (`src/api/routes/encounter.py`) |
| 5.4 | Completed | 2026-04-22 01:15 PM | 2026-04-22 01:25 PM | Add `GET /api/encounter/status` — current encounter state, whose turn, HP summary (`src/api/routes/encounter.py`) |
| 5.5 | Completed | 2026-04-22 01:25 PM | 2026-04-22 01:30 PM | Wire "Start Fight" and "De-escalate" actions from bot and Mini App into encounter endpoints |
| 5.6 | Completed | 2026-04-22 01:30 PM | 2026-04-22 01:40 PM | Write `src/services/recap_service.py` — query event log, generate chronological summary |
| 5.7 | Completed | 2026-04-22 01:40 PM | 2026-04-22 01:45 PM | Add `GET /api/recap` — return formatted recap (`src/api/routes/recap.py`) |
| 5.8 | Completed | 2026-04-22 01:45 PM | 2026-04-22 01:50 PM | Implement `/recap` bot command (`src/bot/handlers/recap.py`) |
| 5.9 | Completed | 2026-04-22 01:50 PM | 2026-04-22 01:55 PM | Review and fill seed content: verify 5 NPCs have full descriptions/hooks, rumor pool has >= 10 entries, event pool has >= 5 local incidents, item/skill/spell catalogs are complete |
| 5.10 | Completed | 2026-04-22 01:55 PM | 2026-04-22 02:05 PM | Add inn local event system — random events (performance, merchant, argument, fight) triggered by time or action (`src/services/inn_service.py`) |
| 5.11 | Completed | 2026-04-22 02:05 PM | 2026-04-22 02:20 PM | End-to-end acceptance test: walk through AC-1 through AC-10 in sequence (`tests/test_acceptance.py`) |
| 5.12 | Completed | 2026-04-22 02:20 PM | 2026-04-22 02:25 PM | Stage all files and commit |

### Phase 5 Summary

- **Changes:** Created `src/services/encounter_service.py` (create/resolve/end encounters with turn order), `src/services/recap_service.py` (chronological event summary with per-type icons), `src/api/routes/encounter.py` (start/act/status endpoints), `src/api/routes/recap.py` (GET /api/recap). Added `trigger_random_event()` to `src/services/inn_service.py` for inn local events. Created `/recap` bot handler. Registered all new routes and handlers in `src/api/app.py` and `src/bot/app.py`. Verified seed content completeness (5 NPCs, 12 rumors, 6 events, 10 items, 10 skills, 6 spells). Wrote `tests/test_acceptance.py` with 11 tests covering AC-1 through AC-10 plus inn events. All 81 tests pass, lint clean.
- **Changes hosted at:** TBD
- **Commit:** `Phase 5: encounters, recap, local events, acceptance verification`
