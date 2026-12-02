import pytest
from mcp.server.mcpserver.exceptions import ToolError
import mcp_tennis as server

@pytest.mark.usefixtures("test_db")
def test_valid_current_ranking():

    rafa_pid = "A002"

    rafa_ranking_result = server.current_ranking(rafa_pid)

    assert rafa_ranking_result["pid"] == rafa_pid
    assert rafa_ranking_result["name"] == "Rafael Nadal"
    assert rafa_ranking_result["rank"] == 1
    assert rafa_ranking_result["points"] == 10480
    assert rafa_ranking_result["date"] == '2025-11-10'


@pytest.mark.usefixtures("test_db")
def test_unknown_player():

    unknown_pid = "unknown"

    with pytest.raises(ToolError):
        server.current_ranking(unknown_pid)


@pytest.mark.usefixtures("test_db")
def test_no_current_ranking():

    andy_pid = "A004"

    with pytest.raises(ToolError):
        server.current_ranking(andy_pid)