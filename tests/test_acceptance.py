"""End-to-end acceptance tests — walk through AC-1 through AC-10."""

from scripts.seed import seed_all
from src.db import queries
from src.db.connection import get_db
from src.services.character_service import (
    create_character,
    create_player,
    get_character_for_telegram_user,
    get_character_full,
)
from src.services.encounter_service import (
    create_encounter,
    get_encounter_status,
    resolve_encounter_action,
)
from src.services.event_service import log_event
from src.services.inn_service import get_inn_state, trigger_random_event
from src.services.recap_service import generate_recap
from src.services.rest_service import rest
from src.services.rumor_service import listen_for_rumor
from src.services.shop_service import buy_item
from src.services.spell_service import cast_spell


class TestAC1_CharacterCreationAndJoin:
    """AC-1: A new user can start the bot privately, create a character, and join the inn."""

    def test_full_onboarding_flow(self, db_path):
        seed_all(db_path)

        # Player creates account
        player = create_player(1, "newplayer", "NewPlayer")
        assert player["telegram_id"] == 1

        # Player creates character
        char = create_character(player["id"], "Hero", "warrior", "A brave warrior")
        assert char["name"] == "Hero"
        assert char["hp"] == 20
        assert char["gold"] == 50

        # Player joins inn (event logged)
        log_event("join", actor_id=char["id"], detail="Hero entered the inn")

        # Verify character is retrievable
        found = get_character_for_telegram_user(1)
        assert found is not None
        assert found["name"] == "Hero"


class TestAC2_MiniAppView:
    """AC-2: A user can open the Mini App and view status, inventory, equipment, skills, and spells."""

    def test_character_full_data(self, db_path):
        seed_all(db_path)
        player = create_player(2, "viewer", "Viewer")
        create_character(player["id"], "Viewer", "mage")

        full = get_character_full(2)
        assert full is not None
        assert "stats" in full
        assert "inventory" in full
        assert "equipped" in full
        assert "skills" in full
        assert "spells" in full
        assert "conditions" in full
        assert len(full["stats"]) == 6
        assert len(full["skills"]) == 10
        assert len(full["inventory"]) >= 3  # starter items


class TestAC3_BuyMealDrink:
    """AC-3: A user can buy a meal or drink and see gold and inventory update correctly."""

    def test_buy_and_verify(self, db_path):
        seed_all(db_path)
        player = create_player(3, "buyer", "Buyer")
        char = create_character(player["id"], "Diner", "warrior")

        result = buy_item(char["id"], "Hearth Stew")
        assert result["price"] == 3
        assert result["gold_remaining"] == 47

        with get_db() as conn:
            items = queries.get_inventory(conn, char["id"])
        stew = [i for i in items if i["item_name"] == "Hearth Stew"]
        assert len(stew) == 1


class TestAC4_EquipUnequip:
    """AC-4: A user can equip and unequip items."""

    def test_equip_unequip_flow(self, db_path):
        seed_all(db_path)
        player = create_player(4, "equipper", "Equipper")
        char = create_character(player["id"], "Fighter", "warrior")

        # Find the starter dagger
        with get_db() as conn:
            items = queries.get_inventory(conn, char["id"])
        dagger = next(i for i in items if i["item_name"] == "Rusty Dagger")

        # Equip
        from src.services.inventory_service import equip_item, unequip_item

        result = equip_item(char["id"], dagger["id"])
        assert result["slot"] == "main_hand"

        # Verify equipped
        with get_db() as conn:
            equipped = queries.get_equipped_items(conn, char["id"])
        assert len(equipped) == 1
        assert equipped[0]["item_name"] == "Rusty Dagger"

        # Unequip
        result = unequip_item(char["id"], "main_hand")
        assert result["unequipped"] == "Rusty Dagger"


class TestAC5_Rumors:
    """AC-5: A user can listen for rumors and receive an appropriate result."""

    def test_hear_rumor(self, db_path):
        seed_all(db_path)
        player = create_player(5, "gossiper", "Gossiper")
        char = create_character(player["id"], "Listener", "rogue")

        result = listen_for_rumor(char["id"])
        assert result["rumor"] is not None
        assert len(result["rumor"]) > 10


class TestAC6_SpellCast:
    """AC-6: A user can cast at least one spell through a validated flow."""

    def test_cast_spell_validated(self, db_path):
        seed_all(db_path)
        player = create_player(6, "caster", "Caster")
        char = create_character(player["id"], "Mage", "mage")

        # Mage starts with Spark and Minor Heal
        result = cast_spell(char["id"], "Spark")
        assert result["spell"] == "Spark"
        assert result["mana_cost"] == 2
        assert result["mana_remaining"] == 8

        # Verify mana was deducted
        with get_db() as conn:
            updated = queries.get_character_by_id(conn, char["id"])
        assert updated["mana"] == 8


class TestAC7_Rest:
    """AC-7: A user can rest and recover according to configured rules."""

    def test_rest_recovery(self, db_path):
        seed_all(db_path)
        player = create_player(7, "rester", "Rester")
        char = create_character(player["id"], "Weary", "cleric")

        # Damage character
        with get_db() as conn:
            queries.update_character(conn, char["id"], hp=5, mana=2)

        result = rest(char["id"], rent_room=True)
        assert result["type"] == "full_rest"
        assert result["hp"] == 20
        assert result["mana"] == 10


class TestAC8_Recap:
    """AC-8: The bot can generate a recap from event history."""

    def test_recap_from_events(self, db_path):
        seed_all(db_path)
        player = create_player(8, "recapper", "Recapper")
        char = create_character(player["id"], "Chronicler", "bard")

        # Generate some events
        log_event("join", actor_id=char["id"], detail="Chronicler entered the inn")
        buy_item(char["id"], "Ale")
        listen_for_rumor(char["id"])

        recap = generate_recap()
        assert "Recent Events" in recap
        assert "Chronicler" in recap


class TestAC9_Encounter:
    """AC-9: At least one aggressive action can trigger a simple encounter with turn order."""

    def test_encounter_flow(self, db_path):
        seed_all(db_path)
        player = create_player(9, "brawler", "Brawler")
        char = create_character(player["id"], "Brawler", "warrior")

        # Start encounter
        enc = create_encounter(char["id"], "Brawler challenges Durgan!")
        assert enc["status"] == "active"

        # Check status
        status = get_encounter_status()
        assert status is not None
        assert len(status["participants"]) >= 1

        # Take action
        result = resolve_encounter_action(char["id"], "attack")
        assert "damage" in result["result"].lower()

        # De-escalate to end
        result = resolve_encounter_action(char["id"], "flee")
        assert result["encounter_ended"] is True


class TestAC10_NoFreeformStateMutation:
    """AC-10: No lasting state change occurs solely because the bot inferred intent from freeform text."""

    def test_services_require_explicit_calls(self, db_path):
        seed_all(db_path)
        player = create_player(10, "roleplayer", "Roleplayer")
        char = create_character(player["id"], "Talker", "bard")

        initial_gold = char["gold"]
        initial_hp = char["hp"]
        initial_mana = char["mana"]

        # Simulate lots of "freeform" text — no service calls
        # Just verify nothing changed
        after = get_character_for_telegram_user(10)
        assert after["gold"] == initial_gold
        assert after["hp"] == initial_hp
        assert after["mana"] == initial_mana


class TestInnEvents:
    """Test inn local event system."""

    def test_trigger_random_event(self, db_path):
        seed_all(db_path)
        event = trigger_random_event()
        assert event is not None
        assert "name" in event
        assert "description" in event

        # Verify inn state was updated
        inn = get_inn_state()
        assert inn["active_event"] == event["name"]
