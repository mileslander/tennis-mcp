import pytest
from mcp.server.mcpserver.exceptions import ToolError
import mcp_tennis as server

@pytest.mark.usefixtures("test_db")
def test_known_player():

    roger_pid = "A003"

    profile_result = server.get_player_profile(roger_pid)

    assert profile_result["player"] == {'pid': 'A003', 'name': 'Roger Federer', 'birthdate': '1981-08-08', 'height': 185, 'turned_pro': 1998, 'birthplace': 'Basel, Switzerland', 'coaches': 'Severin Luthi, Ivan Ljubicic', 'dominant_hand': 'R','backhand': 'One-Handed', 'nationality': 'SUI'}

@pytest.mark.usefixtures("test_db")
def test_unknown_player():
    unknown_pid = "unknown"

    with pytest.raises(ToolError):
        server.get_player_profile(unknown_pid)

@pytest.mark.usefixtures("test_db")
def test_null_fields_profile():

    sam_taylor_atp_pid = "A006"

    profile_result = server.get_player_profile(sam_taylor_atp_pid)

    assert profile_result["player"] == {'pid': 'A006', 'name': 'Sam Taylor', 'birthdate': '1999-02-11', 'height': None, 'turned_pro': None, 'birthplace': None, 'coaches': None, 'dominant_hand': 'R','backhand': None, 'nationality': 'USA'}






