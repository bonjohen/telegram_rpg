"""Parameterized query functions for core entities."""

from sqlite3 import Connection

# --- Players ---


def create_player(
    conn: Connection, telegram_id: int, username: str | None, display_name: str | None
) -> int:
    cur = conn.execute(
        "INSERT INTO players (telegram_id, username, display_name) VALUES (?, ?, ?)",
        (telegram_id, username, display_name),
    )
    return cur.lastrowid


def get_player_by_telegram_id(conn: Connection, telegram_id: int) -> dict | None:
    row = conn.execute("SELECT * FROM players WHERE telegram_id = ?", (telegram_id,)).fetchone()
    return dict(row) if row else None


# --- Characters ---


def create_character(
    conn: Connection, player_id: int, name: str, archetype: str, description: str = ""
) -> int:
    cur = conn.execute(
        "INSERT INTO characters (player_id, name, archetype, description) VALUES (?, ?, ?, ?)",
        (player_id, name, archetype, description),
    )
    return cur.lastrowid


def get_character_by_player_id(conn: Connection, player_id: int) -> dict | None:
    row = conn.execute(
        "SELECT * FROM characters WHERE player_id = ? AND is_active = 1", (player_id,)
    ).fetchone()
    return dict(row) if row else None


def get_character_by_id(conn: Connection, character_id: int) -> dict | None:
    row = conn.execute("SELECT * FROM characters WHERE id = ?", (character_id,)).fetchone()
    return dict(row) if row else None


def update_character(conn: Connection, character_id: int, **fields) -> None:
    if not fields:
        return
    set_clause = ", ".join(f"{k} = ?" for k in fields)
    values = list(fields.values()) + [character_id]
    conn.execute(f"UPDATE characters SET {set_clause} WHERE id = ?", values)


# --- Character Stats ---


def set_character_stat(
    conn: Connection, character_id: int, stat_name: str, base_value: int, modifier: int = 0
) -> None:
    conn.execute(
        """INSERT INTO character_stats (character_id, stat_name, base_value, modifier)
           VALUES (?, ?, ?, ?)
           ON CONFLICT(character_id, stat_name) DO UPDATE SET base_value=excluded.base_value, modifier=excluded.modifier""",
        (character_id, stat_name, base_value, modifier),
    )


def get_character_stats(conn: Connection, character_id: int) -> list[dict]:
    rows = conn.execute(
        "SELECT * FROM character_stats WHERE character_id = ?", (character_id,)
    ).fetchall()
    return [dict(r) for r in rows]


# --- Inventory ---


def add_inventory_item(
    conn: Connection,
    character_id: int,
    item_name: str,
    item_type: str,
    category: str = "misc",
    quantity: int = 1,
    equippable: int = 0,
    consumable: int = 0,
    slot: str | None = None,
    description: str = "",
    sell_value: int = 0,
) -> int:
    # Check if stackable item already exists
    existing = conn.execute(
        "SELECT id, quantity FROM inventory_items WHERE character_id = ? AND item_name = ? AND item_type = ?",
        (character_id, item_name, item_type),
    ).fetchone()
    if existing and not equippable:
        new_qty = existing["quantity"] + quantity
        conn.execute(
            "UPDATE inventory_items SET quantity = ? WHERE id = ?", (new_qty, existing["id"])
        )
        return existing["id"]

    cur = conn.execute(
        """INSERT INTO inventory_items (character_id, item_name, item_type, category, quantity,
           equippable, consumable, slot, description, sell_value)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            character_id,
            item_name,
            item_type,
            category,
            quantity,
            equippable,
            consumable,
            slot,
            description,
            sell_value,
        ),
    )
    return cur.lastrowid


def get_inventory(conn: Connection, character_id: int) -> list[dict]:
    rows = conn.execute(
        "SELECT * FROM inventory_items WHERE character_id = ?", (character_id,)
    ).fetchall()
    return [dict(r) for r in rows]


def get_inventory_item(conn: Connection, item_id: int) -> dict | None:
    row = conn.execute("SELECT * FROM inventory_items WHERE id = ?", (item_id,)).fetchone()
    return dict(row) if row else None


def remove_inventory_item(conn: Connection, item_id: int, quantity: int = 1) -> None:
    item = conn.execute("SELECT quantity FROM inventory_items WHERE id = ?", (item_id,)).fetchone()
    if not item:
        return
    new_qty = item["quantity"] - quantity
    if new_qty <= 0:
        conn.execute("DELETE FROM inventory_items WHERE id = ?", (item_id,))
    else:
        conn.execute("UPDATE inventory_items SET quantity = ? WHERE id = ?", (new_qty, item_id))


# --- Equipped Items ---


def equip_item(conn: Connection, character_id: int, inventory_item_id: int, slot: str) -> None:
    conn.execute(
        """INSERT INTO equipped_items (character_id, inventory_item_id, slot)
           VALUES (?, ?, ?)
           ON CONFLICT(character_id, slot) DO UPDATE SET inventory_item_id=excluded.inventory_item_id""",
        (character_id, inventory_item_id, slot),
    )


def unequip_item(conn: Connection, character_id: int, slot: str) -> None:
    conn.execute(
        "DELETE FROM equipped_items WHERE character_id = ? AND slot = ?", (character_id, slot)
    )


def get_equipped_items(conn: Connection, character_id: int) -> list[dict]:
    rows = conn.execute(
        """SELECT e.slot, i.item_name, i.item_type, i.description, e.inventory_item_id
           FROM equipped_items e JOIN inventory_items i ON e.inventory_item_id = i.id
           WHERE e.character_id = ?""",
        (character_id,),
    ).fetchall()
    return [dict(r) for r in rows]


# --- Skills ---


def create_skill(conn: Connection, name: str, description: str = "", base_modifier: int = 0) -> int:
    cur = conn.execute(
        "INSERT OR IGNORE INTO skills (name, description, base_modifier) VALUES (?, ?, ?)",
        (name, description, base_modifier),
    )
    if cur.lastrowid:
        return cur.lastrowid
    row = conn.execute("SELECT id FROM skills WHERE name = ?", (name,)).fetchone()
    return row["id"]


def add_character_skill(
    conn: Connection, character_id: int, skill_id: int, modifier: int = 0
) -> None:
    conn.execute(
        """INSERT INTO character_skills (character_id, skill_id, modifier) VALUES (?, ?, ?)
           ON CONFLICT(character_id, skill_id) DO UPDATE SET modifier=excluded.modifier""",
        (character_id, skill_id, modifier),
    )


def get_character_skills(conn: Connection, character_id: int) -> list[dict]:
    rows = conn.execute(
        """SELECT s.name, s.description, cs.modifier, s.base_modifier
           FROM character_skills cs JOIN skills s ON cs.skill_id = s.id
           WHERE cs.character_id = ?""",
        (character_id,),
    ).fetchall()
    return [dict(r) for r in rows]


# --- Spells ---


def create_spell(
    conn: Connection,
    name: str,
    description: str = "",
    mana_cost: int = 1,
    target_type: str = "self",
    effect: str = "",
    cooldown_turns: int = 0,
    max_charges: int = 0,
) -> int:
    cur = conn.execute(
        """INSERT OR IGNORE INTO spells (name, description, mana_cost, target_type, effect, cooldown_turns, max_charges)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (name, description, mana_cost, target_type, effect, cooldown_turns, max_charges),
    )
    if cur.lastrowid:
        return cur.lastrowid
    row = conn.execute("SELECT id FROM spells WHERE name = ?", (name,)).fetchone()
    return row["id"]


def add_character_spell(
    conn: Connection, character_id: int, spell_id: int, charges: int = 0
) -> None:
    conn.execute(
        """INSERT INTO character_spells (character_id, spell_id, charges_remaining) VALUES (?, ?, ?)
           ON CONFLICT(character_id, spell_id) DO UPDATE SET charges_remaining=excluded.charges_remaining""",
        (character_id, spell_id, charges),
    )


def get_character_spells(conn: Connection, character_id: int) -> list[dict]:
    rows = conn.execute(
        """SELECT sp.name, sp.description, sp.mana_cost, sp.target_type, sp.effect,
                  cs.charges_remaining, cs.last_cast_at
           FROM character_spells cs JOIN spells sp ON cs.spell_id = sp.id
           WHERE cs.character_id = ?""",
        (character_id,),
    ).fetchall()
    return [dict(r) for r in rows]


# --- Conditions ---


def add_condition(
    conn: Connection,
    character_id: int,
    condition_name: str,
    description: str = "",
    duration_turns: int | None = None,
) -> int:
    cur = conn.execute(
        "INSERT INTO conditions (character_id, condition_name, description, duration_turns) VALUES (?, ?, ?, ?)",
        (character_id, condition_name, description, duration_turns),
    )
    return cur.lastrowid


def get_conditions(conn: Connection, character_id: int) -> list[dict]:
    rows = conn.execute(
        "SELECT * FROM conditions WHERE character_id = ?", (character_id,)
    ).fetchall()
    return [dict(r) for r in rows]


def remove_condition(conn: Connection, character_id: int, condition_name: str) -> None:
    conn.execute(
        "DELETE FROM conditions WHERE character_id = ? AND condition_name = ?",
        (character_id, condition_name),
    )


# --- NPCs ---


def create_npc(
    conn: Connection,
    name: str,
    role: str,
    description: str = "",
    disposition: int = 50,
    conversation_hooks: str = "[]",
    secrets: str = "[]",
) -> int:
    cur = conn.execute(
        """INSERT OR IGNORE INTO npcs (name, role, description, disposition, conversation_hooks, secrets)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (name, role, description, disposition, conversation_hooks, secrets),
    )
    if cur.lastrowid:
        return cur.lastrowid
    row = conn.execute("SELECT id FROM npcs WHERE name = ?", (name,)).fetchone()
    return row["id"]


def get_npc(conn: Connection, name: str) -> dict | None:
    row = conn.execute("SELECT * FROM npcs WHERE name = ?", (name,)).fetchone()
    return dict(row) if row else None


def get_all_npcs(conn: Connection, present_only: bool = False) -> list[dict]:
    if present_only:
        rows = conn.execute("SELECT * FROM npcs WHERE is_present = 1").fetchall()
    else:
        rows = conn.execute("SELECT * FROM npcs").fetchall()
    return [dict(r) for r in rows]


def update_npc_disposition(conn: Connection, npc_id: int, delta: int) -> None:
    conn.execute(
        "UPDATE npcs SET disposition = MIN(100, MAX(0, disposition + ?)) WHERE id = ?",
        (delta, npc_id),
    )


# --- Inn State ---


def get_inn_state(conn: Connection) -> dict | None:
    row = conn.execute("SELECT * FROM inn_state ORDER BY id DESC LIMIT 1").fetchone()
    return dict(row) if row else None


def update_inn_state(conn: Connection, **fields) -> None:
    if not fields:
        return
    fields["updated_at"] = "datetime('now')"
    set_parts = []
    values = []
    for k, v in fields.items():
        if v == "datetime('now')":
            set_parts.append(f"{k} = datetime('now')")
        else:
            set_parts.append(f"{k} = ?")
            values.append(v)
    conn.execute(
        f"UPDATE inn_state SET {', '.join(set_parts)} WHERE id = (SELECT MAX(id) FROM inn_state)",
        values,
    )


def create_inn_state(
    conn: Connection,
    time_of_day: str = "evening",
    crowd_level: str = "moderate",
    noise_level: str = "lively",
    rooms_available: int = 5,
) -> int:
    cur = conn.execute(
        "INSERT INTO inn_state (time_of_day, crowd_level, noise_level, rooms_available) VALUES (?, ?, ?, ?)",
        (time_of_day, crowd_level, noise_level, rooms_available),
    )
    return cur.lastrowid


# --- Transactions ---


def log_transaction(
    conn: Connection,
    character_id: int,
    transaction_type: str,
    item_name: str | None = None,
    amount: int = 0,
    gold_change: int = 0,
) -> int:
    cur = conn.execute(
        "INSERT INTO transactions (character_id, transaction_type, item_name, amount, gold_change) VALUES (?, ?, ?, ?, ?)",
        (character_id, transaction_type, item_name, amount, gold_change),
    )
    return cur.lastrowid


# --- Message Events ---


def log_event(
    conn: Connection,
    event_type: str,
    actor_id: int | None = None,
    target_id: int | None = None,
    detail: str = "",
    is_public: int = 1,
) -> int:
    cur = conn.execute(
        "INSERT INTO message_events (event_type, actor_id, target_id, detail, is_public) VALUES (?, ?, ?, ?, ?)",
        (event_type, actor_id, target_id, detail, is_public),
    )
    return cur.lastrowid


def get_recent_events(conn: Connection, limit: int = 20, public_only: bool = True) -> list[dict]:
    if public_only:
        rows = conn.execute(
            "SELECT * FROM message_events WHERE is_public = 1 ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM message_events ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(r) for r in rows]


# --- Secret Events ---


def log_secret(conn: Connection, character_id: int, event_type: str, detail: str = "") -> int:
    cur = conn.execute(
        "INSERT INTO secret_events (character_id, event_type, detail) VALUES (?, ?, ?)",
        (character_id, event_type, detail),
    )
    return cur.lastrowid


# --- Encounters ---


def create_encounter(conn: Connection, started_by: int, description: str = "") -> int:
    cur = conn.execute(
        "INSERT INTO encounters (started_by, description) VALUES (?, ?)",
        (started_by, description),
    )
    return cur.lastrowid


def get_active_encounter(conn: Connection) -> dict | None:
    row = conn.execute(
        "SELECT * FROM encounters WHERE status = 'active' ORDER BY id DESC LIMIT 1"
    ).fetchone()
    return dict(row) if row else None


def add_turn_order(
    conn: Connection,
    encounter_id: int,
    position: int,
    character_id: int | None = None,
    npc_id: int | None = None,
) -> None:
    conn.execute(
        "INSERT INTO turn_order (encounter_id, character_id, npc_id, position) VALUES (?, ?, ?, ?)",
        (encounter_id, character_id, npc_id, position),
    )
