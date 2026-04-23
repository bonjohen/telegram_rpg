"""Rest and recovery service."""

from src.db import queries
from src.db.connection import get_db

ROOM_COST = 15


def rest(character_id: int, rent_room: bool = False) -> dict:
    """Rest action. Bar rest recovers some HP/mana; room rest recovers all."""
    with get_db() as conn:
        char = queries.get_character_by_id(conn, character_id)
        if not char:
            raise ValueError("Character not found")

        if rent_room:
            # Check room availability
            inn = queries.get_inn_state(conn)
            if not inn or inn["rooms_available"] <= 0:
                raise ValueError("No rooms available tonight")
            if char["gold"] < ROOM_COST:
                raise ValueError(
                    f"Not enough gold for a room. Need {ROOM_COST}, have {char['gold']}"
                )

            # Full rest — restore all HP and mana
            queries.update_character(
                conn,
                character_id,
                hp=char["max_hp"],
                mana=char["max_mana"],
                gold=char["gold"] - ROOM_COST,
            )

            # Update room availability
            queries.update_inn_state(conn, rooms_available=inn["rooms_available"] - 1)

            # Log
            queries.log_transaction(
                conn,
                character_id,
                "room_rental",
                item_name="Room",
                amount=1,
                gold_change=-ROOM_COST,
            )
            queries.log_event(
                conn,
                "rest",
                actor_id=character_id,
                detail=f"{char['name']} rented a room and rested fully",
            )

            # Clear conditions
            conn.execute("DELETE FROM conditions WHERE character_id = ?", (character_id,))

            return {
                "type": "full_rest",
                "hp_restored": char["max_hp"] - char["hp"],
                "mana_restored": char["max_mana"] - char["mana"],
                "gold_spent": ROOM_COST,
                "hp": char["max_hp"],
                "mana": char["max_mana"],
                "gold": char["gold"] - ROOM_COST,
            }
        else:
            # Bar rest — recover partial HP and mana
            hp_recovery = min(5, char["max_hp"] - char["hp"])
            mana_recovery = min(3, char["max_mana"] - char["mana"])

            queries.update_character(
                conn,
                character_id,
                hp=char["hp"] + hp_recovery,
                mana=char["mana"] + mana_recovery,
            )

            queries.log_event(
                conn,
                "rest",
                actor_id=character_id,
                detail=f"{char['name']} rested by the hearth",
            )

            return {
                "type": "bar_rest",
                "hp_restored": hp_recovery,
                "mana_restored": mana_recovery,
                "hp": char["hp"] + hp_recovery,
                "mana": char["mana"] + mana_recovery,
                "gold": char["gold"],
            }
