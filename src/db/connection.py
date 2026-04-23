"""SQLite connection management."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

_db_path: str = ""


def set_db_path(path: str) -> None:
    global _db_path
    _db_path = path


def get_db_path() -> str:
    if not _db_path:
        from src.config import settings

        return settings.database_path
    return _db_path


@contextmanager
def get_db():
    """Yield a sqlite3 connection with row_factory set to Row."""
    path = get_db_path()
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(schema_path: str | None = None) -> None:
    """Create all tables from schema.sql."""
    if schema_path is None:
        schema_path = str(Path(__file__).parent / "schema.sql")

    with open(schema_path) as f:
        schema_sql = f.read()

    path = get_db_path()
    Path(path).parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(path)
    conn.executescript(schema_sql)
    conn.close()
