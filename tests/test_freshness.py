import pytest
import mcp_tennis as server

def test_freshness_fields(test_db):
    with server._connect() as conn:
        result = server._freshness(conn)

    assert result["last_updated"] == "2025-11-10 06:00 UTC"
    assert result["latest_tournament_week"].startswith("week of 2025-11-03")
    assert "notice" not in result          


@pytest.mark.usefixtures("test_db")
def test_freshness_while_downloading(fresh_state):
    fresh_state.status = "downloading"
    fresh_state.bytes_done = 5_000_000
    fresh_state.bytes_total = 10_000_000

    with server._connect() as conn:
        result = server._freshness(conn)

    assert "downloading" in result["notice"]
    assert "5/10 MB" in result["notice"]


@pytest.mark.usefixtures("test_db")
def test_freshness_while_checking(fresh_state):
    fresh_state.status = "checking"

    with server._connect() as conn:
        result = server._freshness(conn)

    assert "Still checking" in result["notice"]


@pytest.mark.usefixtures("test_db")
def test_freshness_while_failed(fresh_state):
    fresh_state.status = "failed"
    fresh_state.error = "HTTP 500"

    with server._connect() as conn:
        result = server._freshness(conn)

    assert "recent matches may be missing" in result["notice"]
    assert "HTTP 500" in result["notice"]
