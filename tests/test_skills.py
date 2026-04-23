"""Tests for skill check service."""

from unittest.mock import patch

import pytest

from scripts.seed import seed_all
from src.services.character_service import create_character, create_player
from src.services.check_service import resolve_check


class TestSkillCheck:
    def test_basic_check(self, db_path):
        seed_all(db_path)
        player = create_player(900, "checker", "Checker")
        char = create_character(player["id"], "Roller", "warrior")

        result = resolve_check(char["id"], "Perception", dc=10)
        assert result["skill"] == "Perception"
        assert 1 <= result["roll"] <= 20
        assert result["dc"] == 10
        assert isinstance(result["success"], bool)

    def test_critical_success(self, db_path):
        seed_all(db_path)
        player = create_player(901, "crit", "Crit")
        char = create_character(player["id"], "Lucky", "rogue")

        with patch("src.services.check_service.random.randint", return_value=20):
            result = resolve_check(char["id"], "Stealth", dc=25)
        assert result["critical"] == "critical_success"
        assert result["success"] is True

    def test_critical_failure(self, db_path):
        seed_all(db_path)
        player = create_player(902, "fail", "Fail")
        char = create_character(player["id"], "Unlucky", "bard")

        with patch("src.services.check_service.random.randint", return_value=1):
            result = resolve_check(char["id"], "Performance", dc=5)
        assert result["critical"] == "critical_failure"
        assert result["success"] is False

    def test_unknown_skill_raises(self, db_path):
        seed_all(db_path)
        player = create_player(903, "bad", "Bad")
        char = create_character(player["id"], "Confused", "warrior")

        with pytest.raises(ValueError, match="not found"):
            resolve_check(char["id"], "FakeSkill", dc=10)
