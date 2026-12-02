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
def test_db(tmp_path, monkeypatch, fresh_state):
    path = build_test_db(tmp_path / "tennis_data.db")
    monkeypatch.setattr(server, "db_path", path)
    fresh_state.status = "up_to_date"
    return path


@pytest.fixture
def fresh_state(monkeypatch):
    s = server.DbState()
    monkeypatch.setattr(server, "state", s)
    return s

@pytest.fixture
def missing_db(tmp_path, monkeypatch):
    path = tmp_path / "missing.db"       
    monkeypatch.setattr(server, "db_path", path)
    return path

@pytest.fixture
def fake_urlopen(monkeypatch):
    """Call fake_urlopen(result): result is bytes to return, or an exception to raise.
    Returns a list that collects the Request objects _refresh_db sends."""
    requests = []

    def install(result):
        def fake(req, timeout=None):
            requests.append(req)
            if isinstance(result, Exception):
                raise result
            return FakeResponse(result)
        monkeypatch.setattr(server.urllib.request, "urlopen", fake)
        return requests

    return install