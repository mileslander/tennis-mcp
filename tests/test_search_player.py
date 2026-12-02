import pytest
from mcp.server.mcpserver.exceptions import ToolError
import mcp_tennis as server

@pytest.mark.usefixtures("test_db")
def test_known_player():

    result = server.search_player("Roger Federer")

    assert result["players"] == [{"pid": "A003", "name": "Roger Federer"}]

@pytest.mark.usefixtures("test_db")
def test_unknown_player():

    with pytest.raises(ToolError):

        server.search_player("Not ProPlayer")

@pytest.mark.usefixtures("test_db")
def test_duplicate_name():

    result = server.search_player("Sam Taylor")

    assert result["players"] == [{"pid": "A006", "name": "Sam Taylor"}, {"pid": "W006", "name": "Sam Taylor"}]
