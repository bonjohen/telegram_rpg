# PDR

## Telegram Inn RPG MVP

### 1. Purpose

This document defines the product design requirements for a Telegram-based role-playing application centered on a single shared inn. The product consists of one Telegram group chat for public roleplay, one Telegram bot that acts as narrator and rules arbiter, one private bot chat per player for confidential interactions, and one Telegram Mini App for character state and structured actions.

This release is intentionally narrow. It establishes a usable, persistent, low-friction roleplay environment without campaign management, world travel, or map-based gameplay.

### 2. Product Summary

Players gather in a Telegram group representing a single inn. They roleplay through normal chat messages. The bot responds as innkeeper, narrator, referee, and local world manager. Mechanical actions such as buying items, casting spells, equipping gear, resting, and resolving checks are performed through explicit bot actions or through the Mini App.

The Mini App is the authoritative user interface for state-heavy interactions including profile, inventory, equipment, skills, spells, gold, and context-aware actions. The backend is authoritative for all state changes.

### 3. Goals

The product must support casual ongoing roleplay in one shared Telegram chat.

The product must maintain persistent character state across sessions.

The product must separate narrative chat from deterministic mechanics.

The product must provide a usable sheet and inventory interface without requiring players to memorize many commands.

The product must establish an architecture that can later expand into multiple rooms, quests, or campaign systems.

### 4. Non-Goals

This release does not include campaigns.

This release does not include a world map, travel, or multiple locations beyond the inn.

This release does not include tactical grid combat.

This release does not include a full character progression system.

This release does not include crafting, housing, guilds, or an advanced economy.

This release does not include autonomous long-memory NPC simulation.

### 5. Users

The primary users are small groups of players using Telegram for written roleplay.

The secondary user is the organizer or operator who configures the bot and manages the shared space.

### 6. Product Scope

The MVP shall include:
character creation,
character sheet display,
inventory,
equipment,
gold tracking,
simple skills,
simple spells,
NPC conversations,
rumors,
shop purchases,
rest actions,
conditions,
public event summaries,
private secrets,
and light encounter handling.

The MVP shall exclude:
campaign management,
location travel,
map rendering,
quest journals beyond simple rumor hooks,
deep narrative branching,
and tactical combat boards.

### 7. Core Design Principles

Narrative text is permissive. State mutation is explicit.

The group chat is the social and narrative surface.

The Mini App is the structured state-management surface.

The backend is authoritative for all mechanics.

The event log is the authoritative history of meaningful actions.

Private information is delivered in private chat, not hidden in public chat.

### 8. System Context

The system consists of four runtime components.

The bot service receives Telegram updates, manages commands, handles callbacks, interprets player intent, and publishes public or private responses.

The backend API validates identity, executes state transitions, and serves Mini App data.

The Mini App frontend renders character state and structured action flows.

The database persists players, characters, inn state, NPCs, inventory, spells, transactions, and event history.

### 9. High-Level User Experience

A player starts a private chat with the bot, creates a character, joins the group, and enters the inn.

In the group, the player roleplays normally.

When the player wants a stateful action, they use a command, a callback action, or the Mini App.

The bot narrates outcomes and updates public state.

When a result should be secret, the bot sends it privately.

### 10. Functional Requirements

#### 10.1 Identity and Onboarding

FR-1. The system shall allow a Telegram user to establish a private chat with the bot.

FR-2. The system shall require private bot initiation before private features are used.

FR-3. The system shall allow a user to create one active character for the inn.

FR-4. The system shall allow a user to join the inn group and bind their Telegram identity to that character.

#### 10.2 Character Management

FR-5. The system shall store the following character data: name, archetype, description, HP, mana or equivalent, gold, stats, skills, spells, conditions, inventory, and equipped items.

FR-6. The system shall expose character state through the Mini App.

FR-7. The system shall support later expansion to multiple characters per user without requiring schema replacement, but only one active character is required in the MVP.

#### 10.3 Public Roleplay

FR-8. The system shall support one Telegram group chat as the inn.

FR-9. The bot shall support commands and structured callbacks in the group.

FR-10. The bot should observe freeform public text when Telegram visibility settings allow it.

FR-11. The bot may respond to freeform roleplay text narratively.

FR-12. The bot shall not apply persistent mechanical state changes based solely on freeform text.

#### 10.4 Structured Actions

FR-13. The system shall support explicit structured actions for at least the following categories: talk, inspect, buy, use item, equip, unequip, cast spell, rest, perform, gamble, intimidate, de-escalate, and start fight.

FR-14. Each structured action shall be validated by the backend before state mutation.

FR-15. Structured actions shall be invokable through commands, callback buttons, or Mini App controls.

#### 10.5 Mini App

FR-16. The system shall provide a Telegram Mini App.

FR-17. The Mini App shall expose the following screens: Overview, Inventory, Equipment, Skills, Spells, and Actions.

FR-18. The Mini App shall display only server-authorized character state.

FR-19. The Mini App shall not directly mutate persistent state without a validated backend action request.

#### 10.6 Inventory and Equipment

FR-20. The system shall support stackable items.

FR-21. The system shall support consumable items.

FR-22. The system shall support equipped item slots.

FR-23. The system shall support item purchase, use, equip, unequip, and sale.

FR-24. The system shall validate ownership, quantity, and slot compatibility before applying item-related state changes.

#### 10.7 Skills and Checks

FR-25. The system shall support a defined set of skills with associated modifiers.

FR-26. The system shall support explicit check resolution through the backend.

FR-27. The system shall support visible public checks and private checks as required by context.

#### 10.8 Spells

FR-28. The system shall support a defined set of simple spells.

FR-29. Each spell shall define at minimum: name, cost, target type, and effect description.

FR-30. The system shall validate available resources, charges, cooldowns, and target legality before allowing a cast.

FR-31. Spell outcomes shall be written to the event log.

#### 10.9 NPCs and Social Systems

FR-32. The MVP shall include at least five NPCs.

FR-33. Each NPC shall define visible description, role, base disposition, conversation hooks, and optional secrets.

FR-34. The system shall support disposition changes for NPCs.

FR-35. The system shall support rumor acquisition through conversation or structured action.

#### 10.10 Inn State

FR-36. The system shall maintain one persistent inn state.

FR-37. Inn state shall include at minimum: time of day, crowd level, noise level, active event, and rooms available.

FR-38. The system shall support small local events such as a performance, merchant arrival, argument, suspicious traveler, or fight.

#### 10.11 Rest and Recovery

FR-39. The system shall support rest actions.

FR-40. Rest actions shall validate funds and context where applicable.

FR-41. Rest actions shall recover defined resources and may update conditions and inn state.

#### 10.12 Secrets and Private Information

FR-42. The system shall support private clue delivery through private bot chat.

FR-43. The system shall distinguish between public results and private results for actions such as inspection, stealth, magical detection, and rumor discovery.

#### 10.13 Encounters

FR-44. The system shall support a minimal structured encounter model.

FR-45. An encounter shall support turn order, actor selection, and resolution of simple actions.

FR-46. The MVP encounter system shall be abstract and shall not require map coordinates or grid movement.

#### 10.14 Event Logging and Recap

FR-47. The system shall persist meaningful actions in an append-oriented event log.

FR-48. The system shall support generation of a recap based on stored events.

FR-49. The event log shall be sufficient to reconstruct recent public continuity without parsing raw chat history.

### 11. User Interface Requirements

#### 11.1 Group Chat Interface

UI-1. The group chat shall support a compact command set.

UI-2. The bot shall provide context-aware inline buttons where possible.

UI-3. Public bot messages should remain concise and readable.

UI-4. Public bot messages should favor narrative plus outcome over verbose mechanical breakdown unless explicitly requested.

#### 11.2 Mini App Overview Screen

UI-5. The Overview screen shall display character name, archetype, HP, mana, gold, active conditions, and equipped summary.

UI-6. The Overview screen shall provide quick entry points to Inventory, Equipment, Skills, Spells, and Actions.

#### 11.3 Inventory Screen

UI-7. The Inventory screen shall display item name, quantity, category, and available actions.

UI-8. The Inventory screen shall support filtering by category.

#### 11.4 Equipment Screen

UI-9. The Equipment screen shall display equipped slots and allow equip and unequip actions.

#### 11.5 Skills Screen

UI-10. The Skills screen shall display skill name, modifier, and short usage description.

#### 11.6 Spells Screen

UI-11. The Spells screen shall display spell name, cost, target type, and availability.

UI-12. A spell cast shall require confirmation.

#### 11.7 Actions Screen

UI-13. The Actions screen shall display context-aware inn actions including Talk to Innkeeper, Buy Food, Buy Drink, Rent Room, Listen for Rumors, Perform, Gamble, Inspect NPC, Cast Spell, Use Item, Rest, Start Fight, and De-escalate.

### 12. Command Surface

The MVP command surface shall include `/join`, `/sheet`, `/look`, `/status`, `/act`, `/roll`, `/inventory`, `/spells`, and `/help`.

The system may include `/recap`, `/rest`, and `/rumors` as optional shortcuts.

### 13. Data Requirements

The system shall persist the following logical entities:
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
and turn order.

The data model shall support one active inn and one active encounter at minimum.

The system shall preserve event order and timestamps for replay and recap.

### 14. Content Requirements

The MVP shall ship with:
one inn,
one base inn description,
one menu for food and drink,
one room-rental flow,
five NPCs,
one small rumor pool,
one small event pool,
one basic item catalog,
one basic skill list,
and one basic spell list.

### 15. Non-Functional Requirements

#### 15.1 Reliability

NFR-1. Persistent state changes shall be atomic at the application level.

NFR-2. The backend shall reject invalid or unauthorized state transitions.

NFR-3. The system shall tolerate bot restarts without loss of persistent character state.

#### 15.2 Performance

NFR-4. Common read actions such as `/status`, `/look`, and Mini App screen loads should feel immediate under normal small-group usage.

NFR-5. The system should support at least one active inn chat with multiple concurrent players without noticeable interaction lag for normal play.

#### 15.3 Maintainability

NFR-6. Domain logic shall be separated from Telegram transport logic.

NFR-7. Mini App rendering shall be separated from state transition logic.

NFR-8. Content such as NPCs, items, rumors, and events should be seedable from structured files.

#### 15.4 Extensibility

NFR-9. The architecture shall support later addition of multiple rooms, more NPCs, additional actions, and campaign layers without replacing the core identity, state, or event models.

#### 15.5 Security

NFR-10. The backend shall validate Telegram Mini App initialization data before authorizing requests.

NFR-11. The backend shall treat all client-supplied state as untrusted.

NFR-12. Authorization checks shall ensure a player can mutate only their own character state unless an action explicitly allows otherwise.

### 16. Technical Requirements

TR-1. The bot service shall support local development and deployable operation.

TR-2. The backend shall expose HTTP endpoints for Mini App data and action execution.

TR-3. The database shall be SQLite in the MVP.

TR-4. The frontend shall be a Telegram Mini App served over HTTPS.

TR-5. The system shall not require Telegram forum topics in the MVP.

### 17. Assumptions

The inn is the sole play location.

Each player has a Telegram account and can start a private chat with the bot.

The operator can configure bot permissions appropriately for the desired level of group-message visibility.

The number of simultaneous players is small enough for a single-process MVP architecture.

### 18. Constraints

The product must work within Telegram’s group chat and Mini App interaction model.

Private features depend on prior user initiation of private bot chat.

The Mini App depends on externally hosted HTTPS delivery.

The MVP shall not depend on LLM inference for correctness of mechanics.

### 19. Acceptance Criteria

AC-1. A new user can start the bot privately, create a character, and join the inn.

AC-2. A user can open the Mini App and view status, inventory, equipment, skills, and spells.

AC-3. A user can buy a meal or drink and see gold and inventory update correctly.

AC-4. A user can equip and unequip items.

AC-5. A user can listen for rumors and receive an appropriate result.

AC-6. A user can cast at least one spell through a validated flow.

AC-7. A user can rest and recover according to configured rules.

AC-8. The bot can generate a recap from event history.

AC-9. At least one aggressive action can trigger a simple encounter with turn order.

AC-10. No lasting state change occurs solely because the bot inferred intent from freeform narrative text.

### 20. Release Definition

The MVP is complete when all acceptance criteria are met and the following product surfaces are operational:
private onboarding,
group join flow,
public inn interaction,
Mini App state screens,
inventory and equipment actions,
rumor and shop systems,
rest and recovery,
private secrets,
event logging,
and basic encounter handling.

### 21. Risks

The main product risk is over-reliance on freeform natural-language interpretation. The design addresses this by requiring explicit confirmation for stateful actions.

The main platform risk is poor bot visibility in group chat if Telegram privacy settings are not configured as expected. The design addresses this by keeping all critical mechanics available through commands, buttons, and private chat.

The main UX risk is cluttering the group with too much mechanics output. The design addresses this by moving state-heavy actions into the Mini App and private chat.

### 22. Deferred Items

Multiple rooms inside the inn.

Forum-topic-based scene separation.

Campaigns and quests.

Advanced combat.

Trading between players.

Crafting.

Long-term economy balancing.

Multiple active characters per user.

Deep NPC memory and scheduling.

### 23. Recommended First Build Order

Implement private onboarding, character creation, and group join.

Implement inn state, `/look`, and `/status`.

Implement the Mini App shell and Overview, Inventory, and Equipment screens.

Implement shops, rumors, NPC disposition, and rest.

Implement skills, spells, secrets, recap, and encounters.
