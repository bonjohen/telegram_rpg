-- Telegram Inn RPG — Full Schema

CREATE TABLE IF NOT EXISTS players (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    telegram_id INTEGER UNIQUE NOT NULL,
    username TEXT,
    display_name TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS characters (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    player_id INTEGER NOT NULL REFERENCES players(id),
    name TEXT NOT NULL,
    archetype TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    hp INTEGER NOT NULL DEFAULT 20,
    max_hp INTEGER NOT NULL DEFAULT 20,
    mana INTEGER NOT NULL DEFAULT 10,
    max_mana INTEGER NOT NULL DEFAULT 10,
    gold INTEGER NOT NULL DEFAULT 50,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS character_stats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    character_id INTEGER NOT NULL REFERENCES characters(id),
    stat_name TEXT NOT NULL,
    base_value INTEGER NOT NULL DEFAULT 10,
    modifier INTEGER NOT NULL DEFAULT 0,
    UNIQUE(character_id, stat_name)
);

CREATE TABLE IF NOT EXISTS inventory_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    character_id INTEGER NOT NULL REFERENCES characters(id),
    item_name TEXT NOT NULL,
    item_type TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'misc',
    quantity INTEGER NOT NULL DEFAULT 1,
    equippable INTEGER NOT NULL DEFAULT 0,
    consumable INTEGER NOT NULL DEFAULT 0,
    slot TEXT,
    description TEXT NOT NULL DEFAULT '',
    sell_value INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS equipped_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    character_id INTEGER NOT NULL REFERENCES characters(id),
    inventory_item_id INTEGER NOT NULL REFERENCES inventory_items(id),
    slot TEXT NOT NULL,
    UNIQUE(character_id, slot)
);

CREATE TABLE IF NOT EXISTS skills (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    base_modifier INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS character_skills (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    character_id INTEGER NOT NULL REFERENCES characters(id),
    skill_id INTEGER NOT NULL REFERENCES skills(id),
    modifier INTEGER NOT NULL DEFAULT 0,
    UNIQUE(character_id, skill_id)
);

CREATE TABLE IF NOT EXISTS spells (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    mana_cost INTEGER NOT NULL DEFAULT 1,
    target_type TEXT NOT NULL DEFAULT 'self',
    effect TEXT NOT NULL DEFAULT '',
    cooldown_turns INTEGER NOT NULL DEFAULT 0,
    max_charges INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS character_spells (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    character_id INTEGER NOT NULL REFERENCES characters(id),
    spell_id INTEGER NOT NULL REFERENCES spells(id),
    charges_remaining INTEGER NOT NULL DEFAULT 0,
    last_cast_at TEXT,
    UNIQUE(character_id, spell_id)
);

CREATE TABLE IF NOT EXISTS conditions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    character_id INTEGER NOT NULL REFERENCES characters(id),
    condition_name TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    duration_turns INTEGER,
    applied_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS npcs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    role TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    disposition INTEGER NOT NULL DEFAULT 50,
    is_present INTEGER NOT NULL DEFAULT 1,
    conversation_hooks TEXT NOT NULL DEFAULT '[]',
    secrets TEXT NOT NULL DEFAULT '[]'
);

CREATE TABLE IF NOT EXISTS inn_state (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    time_of_day TEXT NOT NULL DEFAULT 'evening',
    crowd_level TEXT NOT NULL DEFAULT 'moderate',
    noise_level TEXT NOT NULL DEFAULT 'lively',
    active_event TEXT,
    rooms_available INTEGER NOT NULL DEFAULT 5,
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    character_id INTEGER NOT NULL REFERENCES characters(id),
    transaction_type TEXT NOT NULL,
    item_name TEXT,
    amount INTEGER NOT NULL DEFAULT 0,
    gold_change INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS message_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type TEXT NOT NULL,
    actor_id INTEGER REFERENCES characters(id),
    target_id INTEGER,
    detail TEXT NOT NULL DEFAULT '',
    is_public INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS secret_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    character_id INTEGER NOT NULL REFERENCES characters(id),
    event_type TEXT NOT NULL,
    detail TEXT NOT NULL DEFAULT '',
    delivered INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS encounters (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    status TEXT NOT NULL DEFAULT 'active',
    started_by INTEGER REFERENCES characters(id),
    description TEXT NOT NULL DEFAULT '',
    current_turn INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    ended_at TEXT
);

CREATE TABLE IF NOT EXISTS turn_order (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    encounter_id INTEGER NOT NULL REFERENCES encounters(id),
    character_id INTEGER REFERENCES characters(id),
    npc_id INTEGER REFERENCES npcs(id),
    position INTEGER NOT NULL,
    has_acted INTEGER NOT NULL DEFAULT 0
);
