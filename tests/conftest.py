"""Shared test fixtures."""

import pytest

from src.db.connection import init_db, set_db_path


@pytest.fixture
def db_path(tmp_path):
    """Create a temporary database with full schema."""
    path = str(tmp_path / "test.db")
    set_db_path(path)
    init_db()
    yield path
    set_db_path("")
