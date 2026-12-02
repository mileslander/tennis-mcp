import pytest
from mcp.server.mcpserver.exceptions import ToolError
import mcp_tennis as server

@pytest.mark.usefixtures("missing_db")
def test_connect_missing_db_failed(fresh_state):
    fresh_state.status = "failed"
    fresh_state.error = "HTTP 500"

    with pytest.raises(ToolError, match="HTTP 500"):
        server._connect()


@pytest.mark.usefixtures("missing_db")
def test_connect_missing_db_checking(fresh_state):
    fresh_state.status = "checking"
    fresh_state.bytes_done = 5_000_000
    fresh_state.bytes_total = 10_000_000

    with pytest.raises(ToolError) as exc_info:
        server._connect()

    message = str(exc_info.value)
    assert "downloading for the first time" in message
    assert "5/10 MB" in message

@pytest.mark.usefixtures("missing_db")
def test_connect_missing_db_downloading(fresh_state):
    fresh_state.status = "downloading"
    fresh_state.bytes_done = 5_000_000
    fresh_state.bytes_total = 10_000_000

    with pytest.raises(ToolError) as exc_info:
            server._connect()
    
    message = str(exc_info.value)
    assert "downloading for the first time" in message
    assert "5/10 MB" in message