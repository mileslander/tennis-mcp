import sqlite3
from pathlib import Path

import pytest

import server

SQL_PATH = Path(__file__).parent / "data" / "test_db.sql"


def build_test_db(path: Path) -> Path:
    """Create the test database at path from tests/data/test_db.sql."""
    conn = sqlite3.connect(path)
    try:
        conn.executescript(SQL_PATH.read_text())
        conn.commit()
    finally:
        conn.close()
    return path


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    """Point server.py at a fresh copy of the test database, with the refresh marked up to date."""
    path = build_test_db(tmp_path / "tennis_data.db")
    monkeypatch.setattr(server, "db_path", path)
    monkeypatch.setattr(server.state, "status", "up_to_date")
    return path
