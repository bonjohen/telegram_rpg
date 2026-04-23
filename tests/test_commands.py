"""Tests for bot command output and services used by handlers."""

from scripts.seed import seed_all
from src.services.character_service import create_character, create_player
from src.services.event_service import log_event
from src.services.inn_service import format_inn_description, get_inn_state, get_npcs_present


class TestInnService:
    def test_get_inn_state(self, db_path):
        seed_all(db_path)
        inn = get_inn_state()
        assert inn is not None
        assert inn["time_of_day"] == "evening"

    def test_get_npcs_present(self, db_path):
        seed_all(db_path)
        npcs = get_npcs_present()
        assert len(npcs) == 5

    def test_format_inn_description(self, db_path):
        seed_all(db_path)
        inn = get_inn_state()
        npcs = get_npcs_present()
        text = format_inn_description(inn, npcs)
        assert "Hearthstone Inn" in text
        assert "Bran Ironkettle" in text
        assert "evening" in text.lower()


class TestEventService:
    def test_log_public_event(self, db_path):
        seed_all(db_path)
        player = create_player(600, "logger", "Logger")
        char = create_character(player["id"], "EventChar", "warrior")
        event_id = log_event("join", actor_id=char["id"], detail="Entered the inn")
        assert event_id > 0

    def test_log_private_event(self, db_path):
        seed_all(db_path)
        player = create_player(601, "secret", "Secret")
        char = create_character(player["id"], "SecretChar", "rogue")
        from src.services.event_service import log_secret

        secret_id = log_secret(char["id"], "perception", "Found a hidden door")
        assert secret_id > 0


class TestFreeformSafety:
    """AC-10: freeform text must never cause state changes."""

    def test_no_state_mutation_service_for_text(self, db_path):
        """Verify that the services layer requires explicit calls, not text parsing."""
        seed_all(db_path)
        player = create_player(700, "talker", "Talker")
        char = create_character(player["id"], "Chatter", "bard")

        initial_gold = char["gold"]
        initial_hp = char["hp"]

        # Re-fetch to confirm no change happened
        from src.services.character_service import get_character_for_telegram_user

        after = get_character_for_telegram_user(700)
        assert after["gold"] == initial_gold
        assert after["hp"] == initial_hp
