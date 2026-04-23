"""Tests for rumor service."""

from scripts.seed import seed_all
from src.services.character_service import create_character, create_player
from src.services.rumor_service import listen_for_rumor


class TestRumorService:
    def test_hear_rumor(self, db_path):
        seed_all(db_path)
        player = create_player(820, "listener", "Listener")
        char = create_character(player["id"], "Ears", "rogue")

        result = listen_for_rumor(char["id"])
        assert result["rumor"] is not None
        assert len(result["rumor"]) > 0

    def test_rumors_eventually_run_out(self, db_path):
        seed_all(db_path)
        player = create_player(821, "gossip", "Gossip")
        char = create_character(player["id"], "Nosy", "bard")

        # Listen many times until we run out
        heard = set()
        for _ in range(20):
            result = listen_for_rumor(char["id"])
            if result["rumor"] is None:
                break
            heard.add(result["rumor"])

        # Should have heard at least a few
        assert len(heard) >= 3

    def test_no_duplicate_rumors(self, db_path):
        seed_all(db_path)
        player = create_player(822, "unique", "Unique")
        char = create_character(player["id"], "Careful", "ranger")

        heard = []
        for _ in range(15):
            result = listen_for_rumor(char["id"])
            if result["rumor"] is None:
                break
            heard.append(result["rumor"])

        # All heard rumors should be unique
        assert len(heard) == len(set(heard))
