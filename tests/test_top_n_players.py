import pytest
from mcp.server.mcpserver.exceptions import ToolError
import mcp_tennis as server

@pytest.mark.usefixtures("test_db")
def test_valid_num_players_input():

    result = server.top_n_players(5)

    single_result = server.top_n_players(1)

    result_100 = server.top_n_players(100)

    assert result["players"] == [
        {"rank": 1, "name": "Rafael Nadal", "points": 10480, "date": "2025-11-10", "nationality": "ESP", "birthdate": "1986-06-03"},
        {"rank": 2, "name": "Novak Djokovic", "points": 10150, "date": "2025-11-10", "nationality": "SRB", "birthdate": "1987-05-22"},
        {"rank": 3, "name": "Carlos Alcaraz", "points": 6200, "date": "2025-11-10", "nationality": "ESP", "birthdate": "2003-05-05"},
        {"rank": 4, "name": "Roger Federer", "points": 5300, "date": "2025-11-10", "nationality": "SUI", "birthdate": "1981-08-08"},
        {"rank": 5, "name": "Sam Taylor", "points": 3010, "date": "2025-11-10", "nationality": "USA", "birthdate": "1999-02-11"}]

    assert single_result["players"] == [{"rank": 1, "name": "Rafael Nadal", "points": 10480, "date": "2025-11-10", "nationality": "ESP", "birthdate": "1986-06-03"}]

    assert result_100["players"] == [
            {"rank": 1, "name": "Rafael Nadal", "points": 10480, "date": "2025-11-10", "nationality": "ESP", "birthdate": "1986-06-03"},
            {"rank": 2, "name": "Novak Djokovic", "points": 10150, "date": "2025-11-10", "nationality": "SRB", "birthdate": "1987-05-22"},
            {"rank": 3, "name": "Carlos Alcaraz", "points": 6200, "date": "2025-11-10", "nationality": "ESP", "birthdate": "2003-05-05"},
            {"rank": 4, "name": "Roger Federer", "points": 5300, "date": "2025-11-10", "nationality": "SUI", "birthdate": "1981-08-08"},
            {"rank": 5, "name": "Sam Taylor", "points": 3010, "date": "2025-11-10", "nationality": "USA", "birthdate": "1999-02-11"},
            {"rank": 6, "name": "Alejandro Davidovich Fokina", "points": 2850, "date": "2025-11-10", "nationality": "ESP", "birthdate": "1999-06-05"},
            {"rank": 7, "name": "Rafael Jodar", "points": 2400, "date": "2025-11-10", "nationality": "ESP", "birthdate": None},
            {"rank": 8, "name": "Pablo Carreno Busta", "points": 2100, "date": "2025-11-10", "nationality": "ESP", "birthdate": "1991-07-12"},
            {"rank": 9, "name": "Roberto Bautista Agut", "points": 1950, "date": "2025-11-10", "nationality": "ESP", "birthdate": "1988-04-14"}]


@pytest.mark.usefixtures("test_db")
def test_valid_date_input():

    result = server.top_n_players(num_players=5, date='2025-01-06')

    between_ranking_date_result = server.top_n_players(5, '2025-06-10')

    assert result["players"] == between_ranking_date_result["players"]

    assert result["players"] == [
        {"rank": 1, "name": "Novak Djokovic", "points": 11055, "date": "2025-01-06", "nationality": "SRB", "birthdate": "1987-05-22"},
        {"rank": 2, "name": "Rafael Nadal", "points": 9230, "date": "2025-01-06", "nationality": "ESP", "birthdate": "1986-06-03"},
        {"rank": 3, "name": "Roger Federer", "points": 7600, "date": "2025-01-06", "nationality": "SUI", "birthdate": "1981-08-08"},
        {"rank": 4, "name": "Andy Murray", "points": 4120, "date": "2025-01-06", "nationality": "GBR", "birthdate": "1987-05-15"},
        {"rank": 5, "name": "Carlos Alcaraz", "points": 3900, "date": "2025-01-06", "nationality": "ESP", "birthdate": "2003-05-05"}]


@pytest.mark.usefixtures("test_db")
def test_valid_start_ranking_input():

    result = server.top_n_players(num_players=5, start_ranking=4)

    partial_result = server.top_n_players(num_players=5, start_ranking=7)

    assert result["players"] == [
        {"rank": 4, "name": "Roger Federer", "points": 5300, "date": "2025-11-10", "nationality": "SUI", "birthdate": "1981-08-08"},
        {"rank": 5, "name": "Sam Taylor", "points": 3010, "date": "2025-11-10", "nationality": "USA", "birthdate": "1999-02-11"},
        {"rank": 6, "name": "Alejandro Davidovich Fokina", "points": 2850, "date": "2025-11-10", "nationality": "ESP", "birthdate": "1999-06-05"},
        {"rank": 7, "name": "Rafael Jodar", "points": 2400, "date": "2025-11-10", "nationality": "ESP", "birthdate": None},
        {"rank": 8, "name": "Pablo Carreno Busta", "points": 2100, "date": "2025-11-10", "nationality": "ESP", "birthdate": "1991-07-12"}]

    assert partial_result["players"] == [
        {"rank": 7, "name": "Rafael Jodar", "points": 2400, "date": "2025-11-10", "nationality": "ESP", "birthdate": None},
        {"rank": 8, "name": "Pablo Carreno Busta", "points": 2100, "date": "2025-11-10", "nationality": "ESP", "birthdate": "1991-07-12"},
        {"rank": 9, "name": "Roberto Bautista Agut", "points": 1950, "date": "2025-11-10", "nationality": "ESP", "birthdate": "1988-04-14"}]


@pytest.mark.usefixtures("test_db")
def test_valid_triple_input():

    result = server.top_n_players(num_players=5, date='2025-01-06', start_ranking=4)

    assert result["players"] == [
        {"rank": 4, "name": "Andy Murray", "points": 4120, "date": "2025-01-06", "nationality": "GBR", "birthdate": "1987-05-15"},
        {"rank": 5, "name": "Carlos Alcaraz", "points": 3900, "date": "2025-01-06", "nationality": "ESP", "birthdate": "2003-05-05"},
        {"rank": 6, "name": "Roberto Bautista Agut", "points": 3450, "date": "2025-01-06", "nationality": "ESP", "birthdate": "1988-04-14"},
        {"rank": 7, "name": "Pablo Carreno Busta", "points": 3100, "date": "2025-01-06", "nationality": "ESP", "birthdate": "1991-07-12"}]


@pytest.mark.usefixtures("test_db")
def test_no_rankings_before_date_input():

    with pytest.raises(ToolError):
        server.top_n_players(num_players=5, date='2024-01-06')


@pytest.mark.usefixtures("test_db")
def test_invalid_num_players_input():

    with pytest.raises(ToolError):
        server.top_n_players(0)

    with pytest.raises(ToolError):
        server.top_n_players(-15)

    with pytest.raises(ToolError):
        server.top_n_players(101)


@pytest.mark.usefixtures("test_db")
def test_invalid_date_input():

    with pytest.raises(ToolError):
        server.top_n_players(num_players=5, date="2025/01/06")

@pytest.mark.usefixtures("test_db")
def test_invalid_start_ranking_input():

    with pytest.raises(ToolError):
        server.top_n_players(num_players=10, start_ranking=15)

    with pytest.raises(ToolError):
        server.top_n_players(num_players=10, start_ranking=-15)