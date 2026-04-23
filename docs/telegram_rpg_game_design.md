# Product Design Requirements

## Telegram Inn RPG MVP

### 1. Document purpose

This document defines the first-release product requirements for a Telegram-based role-playing application centered on a single inn. The product uses one Telegram group chat for shared roleplay, one Telegram bot as innkeeper and referee, and one Telegram Mini App for character state such as profile, equipment, inventory, skills, spells, and gold. Telegram’s current platform supports this split: bots manage chat interactions, while Mini Apps provide richer UI launched from buttons or the bot menu and must be served from a web URL. ([Telegram Core][1])

### 2. Product summary

Players gather in one shared Telegram chat and speak in character. The bot acts as narrator, innkeeper, referee, and state manager. The inn is the whole world for this release. There are no campaigns, no overworld travel, no map system, and no multi-location progression. The Mini App is the structured interface for character management and action selection. Public chat is for roleplay. Structured actions are for mechanics.

The product should feel like a persistent tavern scene that supports casual, ongoing play. A player should be able to enter the inn, create a character, talk to NPCs, buy food or drink, listen for rumors, use skills, cast simple spells, rest, inspect others, manage inventory, and trigger small local incidents such as arguments or tavern fights.

### 3. Goals

The first goal is to create a usable shared roleplay experience inside Telegram with very little friction.

The second goal is to separate narrative chat from deterministic game state so the bot can remain reliable.

The third goal is to provide a real interface for sheet and inventory management rather than relying on chat commands alone.

The fourth goal is to establish a data model and bot pattern that can later expand into multiple rooms, quests, or campaigns without requiring a rewrite.

### 4. Non-goals

This release does not include campaign management.

This release does not include map navigation, travel, world exploration, or dungeon systems.

This release does not include a full tactical combat board.

This release does not include user-to-user direct trading beyond simple controlled flows.

This release does not include crafting, housing, guilds, or long-term economy systems.

This release does not require AI-generated deep memory for every NPC. NPC behavior may be scripted and stateful without being fully generative.

### 5. Users

The primary users are small groups of players using Telegram group chat for freeform roleplay.

The secondary user is the game organizer, who may also be a player, and who needs the bot to maintain order, state, and continuity.

The system should work for groups that want light mechanics without giving up the feel of shared written storytelling.

### 6. Core product concept

The inn group chat is the public stage. Players type normal messages there. The bot responds in-world, describes the environment, introduces NPC reactions, and announces public outcomes.

The Mini App is the private control surface. It shows the player’s character sheet, inventory, equipment, gold, skills, spells, conditions, and context-aware actions.

The backend is the authority on all state changes. The bot does not permanently change state based on freeform text alone. Freeform text may suggest intent, but the player must confirm a structured action before any mechanical change is committed.

### 7. Telegram platform requirements

The bot must support both a public group chat and private one-to-one chat with each player.

Each player must start a private chat with the bot before using private features. That is required so the bot can communicate with them directly in Telegram. Telegram bots always receive private-chat messages from users, while group visibility depends on permissions and privacy settings. Bots with privacy mode enabled do not receive all ordinary group messages; bot admins and bots with privacy mode disabled receive all messages except those from other bots. ([Telegram Core][2])

The Mini App must be launchable from the bot menu and from inline or keyboard buttons. Telegram Mini Apps launched this way receive Telegram session context, theme settings, and initialization data. Telegram also provides `query_id` flows for Mini Apps launched from inline buttons so results can be sent back into chat through the bot. ([Telegram Core][1])

The Mini App backend must validate Telegram `initData` server-side and must not trust `initDataUnsafe`. Telegram’s Mini App documentation explicitly warns that unvalidated client-side data should not be trusted. ([Telegram Core][1])

### 8. Product behavior

#### 8.1 Public interaction model

Players roleplay in the inn chat.

The bot may respond conversationally to roleplay text.

If a player’s message implies a mechanical action, the bot should offer a structured follow-up such as Talk, Buy, Inspect, Roll, Cast, Rest, Steal, Intimidate, or Start Fight.

No persistent mechanical state change should occur until the player confirms through a command, callback button, or Mini App action.

#### 8.2 Private interaction model

Private chat is used for:
character creation,
secret clues,
private observations,
spell targeting confirmations,
sheet management,
inventory management,
equipment changes,
status review,
and sensitive outcomes such as failed stealth checks not immediately visible to others.

#### 8.3 State model

The system stores and controls:
player identity,
character identity,
HP,
mana or equivalent,
gold,
stats,
skills,
spells,
conditions,
inventory,
equipment,
NPC disposition,
current inn state,
and event history.

The event history is the canonical record of meaningful actions.

### 9. MVP feature set

The product must provide:

Character creation.

Character sheet display.

Inventory display and management.

Equipment display and management.

Gold tracking.

Shop purchases.

Rumor discovery.

NPC conversations.

Skill checks.

Simple spell casting.

Resting.

Condition tracking.

Public event summaries.

Simple local incidents such as a bard performance, suspicious traveler, merchant arrival, argument, or bar fight.

Optional light turn-based encounter flow for tavern violence.

### 10. User flows

#### 10.1 New player onboarding

A player opens the bot privately.

The bot presents a welcome message and character creation entry point.

The player creates a character.

The player joins the inn group and sends `/join`.

The bot links the Telegram user to the created character and announces their arrival.

#### 10.2 Entering play

A player in the inn sends `/look`.

The bot describes the room, notable NPCs, current mood, and active event.

The bot may include action buttons such as Talk to Innkeeper, Buy Drink, Listen for Rumors, Open Sheet, or Rest.

#### 10.3 Managing character state

A player sends `/sheet` or presses the menu button.

The Mini App opens.

The player can inspect status, inventory, equipment, skills, spells, and action shortcuts.

#### 10.4 Buying and using items

A player opens the Actions or Inventory screen.

The player selects Buy Food, Buy Drink, Use Item, Equip, Unequip, Sell, or Give.

The backend validates ownership, quantity, funds, and context.

The backend commits the result and the bot announces public outcomes where appropriate.

#### 10.5 Rumor and social play

A player chooses Listen for Rumors or targets an NPC for conversation.

The system may require a persuasion-style action, a payment, or a waiting condition.

The result may be public or private depending on the nature of the rumor.

#### 10.6 Spell flow

A player opens the spell list, selects a spell, then confirms the target and cost.

The backend validates charges, mana, cooldown, and legality.

The bot narrates the result and writes the event.

#### 10.7 Rest flow

A player rents a room or rests in the common room.

The backend validates funds and conditions.

The system applies simple restoration rules and may advance the inn state.

### 11. Functional requirements

#### FR-1 Character management

The system shall allow each Telegram user to create one active character for the inn.

The system shall store basic archetype, name, description, HP, mana, gold, stats, skills, spells, inventory, and equipment.

The system shall permit later extension to multiple characters per user, but that is not required in this release.

#### FR-2 Group roleplay support

The system shall support one Telegram group chat as the inn.

The bot shall respond to commands and structured interactions.

The bot should also observe freeform roleplay text when group visibility settings allow it. ([Telegram Core][2])

#### FR-3 Mini App support

The system shall provide a Telegram Mini App for sheet and action management.

The Mini App shall support Overview, Inventory, Equipment, Skills, Spells, and Actions screens.

The Mini App shall use Telegram theme parameters when available. Telegram exposes theme and viewport information through the WebApp object. ([Telegram Core][1])

#### FR-4 Deterministic action handling

The system shall validate all mechanical actions on the backend.

The client shall never be trusted to mutate gold, HP, inventory, cooldowns, or NPC state directly.

#### FR-5 Inventory and equipment

The system shall support stackable items, consumables, equipped slots, and simple item metadata.

The system shall support buy, use, equip, unequip, and sell actions.

#### FR-6 Skills and spells

The system shall support simple skills with modifiers.

The system shall support simple spells with target type, resource cost, and optional cooldown or charge tracking.

#### FR-7 NPC interactions

The system shall support at least five initial NPCs:
Innkeeper,
Barmaid,
Mercenary,
Bard,
Suspicious Traveler.

Each NPC shall have visible description, role, base disposition, and topic hooks.

#### FR-8 Inn state

The system shall support a single persistent inn state including:
time of day,
crowd level,
noise level,
active event,
rooms available.

#### FR-9 Event logging

The system shall persist meaningful actions in an event log.

The system shall support recap generation from the event log.

#### FR-10 Secrets

The system shall support private clue delivery through private chat.

### 12. User experience requirements

The group chat experience should remain readable and social.

The Mini App should handle state-heavy interfaces such as inventory and spells.

The user should rarely need to memorize commands. Buttons and action surfaces should be preferred.

The product should feel immediate. Common actions should take one to three taps after the player decides to act.

The system should not interrupt roleplay with verbose mechanical output unless a meaningful action occurs.

### 13. Screen requirements

#### 13.1 Overview screen

Must show:
character name,
archetype,
HP,
mana,
gold,
conditions,
equipped weapon,
equipped armor,
quick actions.

#### 13.2 Inventory screen

Must show:
item name,
quantity,
category,
use/equip/sell/give options where applicable.

#### 13.3 Equipment screen

Must show:
main hand,
off hand,
armor,
accessories.

#### 13.4 Skills screen

Must show:
skill name,
modifier,
short description,
common use.

#### 13.5 Spells screen

Must show:
spell name,
cost,
charges or cooldown,
short effect,
cast entry point.

#### 13.6 Actions screen

Must show:
Talk to Innkeeper,
Buy Food,
Buy Drink,
Rent Room,
Listen for Rumors,
Perform,
Gamble,
Inspect NPC,
Cast Spell,
Use Item,
Rest,
Start Fight,
De-escalate.

### 14. Data requirements

The minimum persistent entities are:
players,
characters,
character stats,
inventory items,
equipped items,
skills,
character skills,
spells,
character spells,
conditions,
NPCs,
inn state,
transactions,
message events,
secret events,
encounters,
turn order.

The design must support SQLite for the MVP.

The design should preserve an append-friendly event history so summaries and debugging are easy.

### 15. Architecture requirements

The product shall use a bot service, backend API, Mini App frontend, and database.

The preferred bot framework is `python-telegram-bot`, because it provides current Bot API support, async application patterns, and Web App related objects and examples. Current official documentation shows active v22.x documentation and Web App-related support points. ([Python Telegram Bot][3])

The backend API should validate Mini App session data, enforce authorization, and apply all state transitions.

The frontend should be a thin client over backend APIs.

The database should be SQLite for MVP simplicity.

### 16. Technical constraints

The bot must be able to run in polling mode for development and webhook mode for deployment. Official `python-telegram-bot` examples document custom webhook setups alongside PTB applications. ([Python Telegram Bot][4])

The Mini App must be hosted over HTTPS and reachable by Telegram clients. Telegram Mini App launch flows rely on a URL configured for the bot’s menu button or inline button entry points. ([Telegram Core][1])

The system must not rely on Telegram forum topics or `message_thread_id` in this release. Those may be added later.

### 17. Security requirements

The backend shall validate Telegram Mini App initialization data.

The backend shall authorize every state-changing request against the Telegram user identity.

The backend shall reject requests that attempt to mutate character state without verified ownership.

The product shall maintain server-side authority over all mechanical outcomes.

### 18. Content requirements

The MVP must ship with:
one inn,
five NPCs,
a food and drink menu,
basic rentable rooms,
a rumor pool,
a small item catalog,
a basic skill set,
a basic spell set,
and a small event pool.

### 19. Acceptance criteria

The MVP is acceptable when all of the following are true.

A player can start the bot privately, create a character, and join the inn chat.

A player can open the Mini App and view their character status, inventory, equipment, skills, and spells.

A player can buy a drink or meal and see gold and inventory update correctly.

A player can listen for rumors and receive either a public or private result.

A player can equip and unequip items.

A player can cast at least one spell through a validated flow.

A player can rest and recover according to simple rules.

The bot can produce a recap from stored event history.

At least one aggressive action can trigger a simple structured encounter.

No lasting state change depends solely on freeform prose.

### 20. Release recommendation

The first release should be built in five stages.

Stage one should implement private onboarding, character creation, group join, look, and status.

Stage two should implement the Mini App shell and overview, inventory, and equipment screens.

Stage three should implement shop flows, rumors, NPC disposition, and rest.

Stage four should implement skills, spells, and private secrets.

Stage five should implement light encounters, recap, and polish.

### 21. Final product position

This product is not a full virtual tabletop. It is a lightweight social RPG room with persistent character state, designed specifically for Telegram. Its strength is low friction, shared narrative play, and enough mechanics to create continuity without overwhelming the chat.

If you want, the next step should be the actual `PDR.md` content rewritten into your preferred implementation style with exact section names and tighter engineering language only.

[1]: https://core.telegram.org/bots/webapps?utm_source=chatgpt.com "Telegram Mini Apps"
[2]: https://core.telegram.org/bots/faq?utm_source=chatgpt.com "Bots FAQ"
[3]: https://docs.python-telegram-bot.org/en/v22.2/telegram.bot.html?utm_source=chatgpt.com "python-telegram-bot v22.2"
[4]: https://docs.python-telegram-bot.org/en/stable/_sources/examples.customwebhookbot.rst.txt?utm_source=chatgpt.com "examples.customwebhookbot.rst. ..."
