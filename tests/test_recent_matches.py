import pytest
from mcp.server.mcpserver.exceptions import ToolError
import mcp_tennis as server

# Djokovic's (A001) matches in the test database, newest first.
RG_2025_F = {"tournament": "Roland Garros", "date": "2025-05-26", "round": "F", "wname": "Rafael Nadal", "wseed": 2, "wrank": 2, "lname": "Novak Djokovic", "lseed": 1, "lrank": 1, "score": "6-4 6-3 2-6 7-5", "minutes": 224}
IW_2025_F = {"tournament": "Indian Wells", "date": "2025-03-03", "round": "F", "wname": "Novak Djokovic", "wseed": 1, "wrank": 1, "lname": "Sam Taylor", "lseed": None, "lrank": 64, "score": "6-2 6-1", "minutes": 61}
IW_2025_SF = {"tournament": "Indian Wells", "date": "2025-03-03", "round": "SF", "wname": "Novak Djokovic", "wseed": 1, "wrank": 1, "lname": "Roger Federer", "lseed": 3, "lrank": 4, "score": "6-4 6-4", "minutes": 95}
WIM_2024_F = {"tournament": "Wimbledon", "date": "2024-07-01", "round": "F", "wname": "Novak Djokovic", "wseed": 1, "wrank": 1, "lname": "Roger Federer", "lseed": 2, "lrank": 3, "score": "7-6(5) 6-1 7-6(4)", "minutes": 170}
WIM_2024_SF = {"tournament": "Wimbledon", "date": "2024-07-01", "round": "SF", "wname": "Novak Djokovic", "wseed": 1, "wrank": 1, "lname": "Rafael Nadal", "lseed": 3, "lrank": 2, "score": "6-3 3-6 7-6(2) 6-4", "minutes": 210}
AO_2024_F = {"tournament": "Australian Open", "date": "2024-01-15", "round": "F", "wname": "Rafael Nadal", "wseed": 2, "wrank": 2, "lname": "Novak Djokovic", "lseed": 1, "lrank": 1, "score": "6-7(3) 6-4 3-6 7-5 6-4", "minutes": 291}
AO_2024_SF = {"tournament": "Australian Open", "date": "2024-01-15", "round": "SF", "wname": "Novak Djokovic", "wseed": 1, "wrank": 1, "lname": "Roger Federer", "lseed": 3, "lrank": 3, "score": "7-6(4) 6-4 6-3", "minutes": 165}
AO_2024_QF = {"tournament": "Australian Open", "date": "2024-01-15", "round": "QF", "wname": "Novak Djokovic", "wseed": 1, "wrank": 1, "lname": "Andy Murray", "lseed": 8, "lrank": 12, "score": "6-3 6-2 6-4", "minutes": 118}


@pytest.mark.usefixtures("test_db")
def test_valid_input():

    result = server.recent_matches("A001", 5)

    single_result = server.recent_matches("A001", 1)

    result_100 = server.recent_matches("A001", 100)

    assert result["matches"] == [RG_2025_F, IW_2025_F, IW_2025_SF, WIM_2024_F, WIM_2024_SF]

    assert single_result["matches"] == [RG_2025_F]

    assert result_100["matches"] == [RG_2025_F, IW_2025_F, IW_2025_SF, WIM_2024_F, WIM_2024_SF, AO_2024_F, AO_2024_SF, AO_2024_QF]

@pytest.mark.usefixtures("test_db")
def test_valid_date_input():

    result = server.recent_matches("A001", 5, '2025-03-03')

    between_result = server.recent_matches("A001", 5, '2025-04-26')

    assert result["matches"] == between_result["matches"]

    assert result["matches"] == [IW_2025_F, IW_2025_SF, WIM_2024_F, WIM_2024_SF, AO_2024_F]

@pytest.mark.usefixtures("test_db")
def test_player_without_matches():

    with pytest.raises(ToolError):
        server.recent_matches("A010", 5)

    with pytest.raises(ToolError):
        server.recent_matches("A010", 5, '2025-03-03')

@pytest.mark.usefixtures("test_db")
def test_unknown_player():

    with pytest.raises(ToolError):
        server.recent_matches("unknown", 5)

    with pytest.raises(ToolError):
        server.recent_matches("unknown", 5, '2025-03-03')

@pytest.mark.usefixtures("test_db")
def test_invalid_num_matches_input():

    with pytest.raises(ToolError):
        server.recent_matches("A001", 0)

    with pytest.raises(ToolError):
        server.recent_matches("A001", 101)


@pytest.mark.usefixtures("test_db")
def test_invalid_date_input():

    with pytest.raises(ToolError):
        server.recent_matches("A001", 5, '2025/03/03')
