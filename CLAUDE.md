# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Telegram-based RPG set in a single persistent inn. Players roleplay in a shared Telegram group chat; a bot acts as innkeeper/narrator/referee; a Telegram Mini App provides structured UI for character management and actions. SQLite stores all game state.

**Status:** Design phase — two specification documents exist, no implementation code yet.

## Architecture (Four Components)

1. **Telegram Bot Service** — `python-telegram-bot` v22.x. Handles group chat narration, private chat onboarding, commands (`/join`, `/sheet`, `/look`, `/status`, `/act`, `/roll`, `/inventory`, `/spells`, `/recap`, `/rest`, `/rumors`, `/help`). Polling mode for dev, webhook for production.
2. **Backend API** — Python HTTP service (Flask or FastAPI). Authoritative for all state mutations. Validates Telegram Mini App `initData` server-side. Enforces character-ownership authorization.
3. **Telegram Mini App** — Thin HTML/CSS/JS client. Screens: Overview, Inventory, Equipment, Skills, Spells, Actions. Never mutates state directly — all changes go through the backend API.
4. **SQLite Database** — Persistent character state, inventory, equipment, skills, spells, NPC disposition, inn state, and append-only event log.

## Key Design Constraints

- Backend is the sole authority for game state; no client-side trust.
- Freeform chat text alone never causes permanent state changes — mechanics require explicit structured actions.
- The inn is the entire world for MVP; no multi-location, travel, or campaign systems.
- NPC behavior is scripted/stateful, not generative AI.
- Event history is append-only (used for `/recap`).

## Design Documents

- `docs/telegram_rpg_game_design.md` — Product design spec: goals, user stories, core concept, interaction flows, NPC definitions, content requirements.
- `docs/telegram_rpg_game_pdr.md` — Physical design requirements: functional specs, UI requirements, data model, security, technical constraints.

## Planned Tech Stack

- Python 3.12+
- `python-telegram-bot` >= 22.0
- FastAPI (backend API)
- SQLite (raw SQL with thin Python helpers)
- pytest (testing), ruff (linting/formatting)

## MVP Build Order (from PDR)

1. Foundation — character creation, `/join`, `/look`, `/status`
2. Mini App shell — Overview, Inventory, Equipment screens
3. Interaction systems — shop, rumors, NPC conversation, rest
4. Mechanics — skill checks, spell casting, private secrets
5. Polish — encounters with turn order, recap generation, balance
