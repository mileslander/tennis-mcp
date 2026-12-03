import pytest
from mcp.server.mcpserver.exceptions import ToolError
import mcp_tennis as server

@pytest.mark.usefixtures("test_db")
def test_known_h2h():
    novak_pid = "A001"
    rafa_pid = "A002"

    h2h_result = server.head_to_head(novak_pid, rafa_pid)

    flipped_h2h_result = server.head_to_head(rafa_pid, novak_pid)

    novak_wins = 1
    rafa_wins = 2

    assert h2h_result["players"] == [{"pid": novak_pid, "name": "Novak Djokovic", "wins": novak_wins}, {"pid": rafa_pid, "name": "Rafael Nadal", "wins": rafa_wins}]
    assert h2h_result["summary"] == f"Novak Djokovic {novak_wins}–{rafa_wins} Rafael Nadal"

    assert flipped_h2h_result["players"] == [{"pid": rafa_pid, "name": "Rafael Nadal", "wins": rafa_wins}, {"pid": novak_pid, "name": "Novak Djokovic", "wins": novak_wins}]
    assert flipped_h2h_result["summary"] == f"Rafael Nadal {rafa_wins}–{novak_wins} Novak Djokovic"

@pytest.mark.usefixtures("test_db")
def test_known_wta_h2h():

    serena_pid = "W001"
    venus_pid = "W002"

    h2h_result = server.head_to_head(serena_pid, venus_pid)

    serena_wins = 2
    venus_wins = 0

    assert h2h_result["players"] == [{"pid": serena_pid, "name": "Serena Williams", "wins": serena_wins}, {"pid": venus_pid, "name": "Venus Williams", "wins": venus_wins}]
    assert h2h_result["summary"] == f"Serena Williams {serena_wins}–{venus_wins} Venus Williams"

@pytest.mark.usefixtures("test_db")
def test_no_matches_h2h():

    roger_pid = "A003"
    sam_pid = "A006"

    h2h_result = server.head_to_head(roger_pid, sam_pid)

    roger_wins = 0
    sam_wins = 0

    assert h2h_result["players"] == [{"pid": roger_pid, "name": "Roger Federer", "wins": roger_wins}, {"pid": sam_pid, "name": "Sam Taylor", "wins": sam_wins}]
    assert h2h_result["summary"] == f"Roger Federer {roger_wins}–{sam_wins} Sam Taylor"

@pytest.mark.usefixtures("test_db")
def test_unknown_h2h():

    rafa_pid = "A002"
    unknown_pid = "unknown"

    with pytest.raises(ToolError):
        server.head_to_head(rafa_pid, unknown_pid)

    with pytest.raises(ToolError):
        server.head_to_head(unknown_pid, rafa_pid)

    with pytest.raises(ToolError):
        server.head_to_head(unknown_pid, unknown_pid)

@pytest.mark.usefixtures("test_db")
def test_walkover_not_counted():
    # Federer's only "win" over Djokovic in the test data is a walkover.
    novak_pid = "A001"
    roger_pid = "A003"

    h2h_result = server.head_to_head(novak_pid, roger_pid)

    assert h2h_result["players"] == [{"pid": novak_pid, "name": "Novak Djokovic", "wins": 3}, {"pid": roger_pid, "name": "Roger Federer", "wins": 0}]
