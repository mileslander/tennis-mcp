import pytest
from mcp.server.mcpserver.exceptions import ToolError
import mcp_tennis as server

@pytest.mark.usefixtures("test_db")
def test_known_player_valid_date():
    
    novak_pid = "A001"
    ranking_date = '2025-01-06'

    ranking_result = server.ranking_at_date(novak_pid, ranking_date)

    assert ranking_result["pid"] == novak_pid
    assert ranking_result["name"] == "Novak Djokovic"
    assert ranking_result["rank"] == 1
    assert ranking_result["points"] == 11055
    assert ranking_result["date"] == '2025-01-06'


@pytest.mark.usefixtures("test_db")
def test_known_player_date_between_rankings():

    novak_pid = 'A001'
    between_date = '2025-06-10'

    ranking_result = server.ranking_at_date(novak_pid, between_date)

    assert ranking_result["pid"] == novak_pid
    assert ranking_result["name"] == "Novak Djokovic"
    assert ranking_result["rank"] == 1
    assert ranking_result["points"] == 11055
    assert ranking_result["date"] == '2025-01-06'

@pytest.mark.usefixtures("test_db")
def test_player_not_ranked_on_date():

    jodar_pid = 'A009'
    invalid_date = '2025-01-06'

    with pytest.raises(ToolError):
        server.ranking_at_date(jodar_pid, invalid_date)

@pytest.mark.usefixtures("test_db")
def test_invalid_date_format():

    jodar_pid = 'A009'
    invalid_date_formatting = '2025/1/06'

    with pytest.raises(ToolError):
        server.ranking_at_date(jodar_pid, invalid_date_formatting)

@pytest.mark.usefixtures("test_db")
def test_unknown_player():

    unknown_pid = "unknown"
    date = '2025-01-06'

    with pytest.raises(ToolError):
        server.ranking_at_date(unknown_pid, date)