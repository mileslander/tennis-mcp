import pytest
from mcp.server.mcpserver.exceptions import ToolError
import mcp_tennis as server

@pytest.mark.usefixtures("test_db")
def test_country_over_5_players():

    spain_result = server.best_national_players("ESP")

    spain_6_result = server.best_national_players("ESP", 6)

    spain_1_result = server.best_national_players("ESP", 1)

    spain_50_result = server.best_national_players("ESP", 50)

    assert spain_result["players"] == [
        {"name": "Rafael Nadal", "pid": "A002", "rank": 1, "birthdate": "1986-06-03", "birthplace": "Manacor, Spain"},
        {"name": "Carlos Alcaraz", "pid": "A005", "rank": 3, "birthdate": "2003-05-05", "birthplace": "El Palmar, Spain"},
        {"name": "Alejandro Davidovich Fokina", "pid": "A007", "rank": 6, "birthdate": "1999-06-05", "birthplace": "Rincon de la Victoria, Spain"},
        {"name": "Rafael Jodar", "pid": "A009", "rank": 7, "birthdate": None, "birthplace": None},
        {"name": "Pablo Carreno Busta", "pid": "A008", "rank": 8, "birthdate": "1991-07-12", "birthplace": "Gijon, Spain"}]

    assert spain_6_result["players"] == [
        {"name": "Rafael Nadal", "pid": "A002", "rank": 1, "birthdate": "1986-06-03", "birthplace": "Manacor, Spain"},
        {"name": "Carlos Alcaraz", "pid": "A005", "rank": 3, "birthdate": "2003-05-05", "birthplace": "El Palmar, Spain"},
        {"name": "Alejandro Davidovich Fokina", "pid": "A007", "rank": 6, "birthdate": "1999-06-05", "birthplace": "Rincon de la Victoria, Spain"},
        {"name": "Rafael Jodar", "pid": "A009", "rank": 7, "birthdate": None, "birthplace": None},
        {"name": "Pablo Carreno Busta", "pid": "A008", "rank": 8, "birthdate": "1991-07-12", "birthplace": "Gijon, Spain"},
        {"name": "Roberto Bautista Agut", "pid": "A010", "rank": 9, "birthdate": "1988-04-14", "birthplace": "Castellon, Spain"}]

    assert spain_50_result["players"] == [
            {"name": "Rafael Nadal", "pid": "A002", "rank": 1, "birthdate": "1986-06-03", "birthplace": "Manacor, Spain"},
            {"name": "Carlos Alcaraz", "pid": "A005", "rank": 3, "birthdate": "2003-05-05", "birthplace": "El Palmar, Spain"},
            {"name": "Alejandro Davidovich Fokina", "pid": "A007", "rank": 6, "birthdate": "1999-06-05", "birthplace": "Rincon de la Victoria, Spain"},
            {"name": "Rafael Jodar", "pid": "A009", "rank": 7, "birthdate": None, "birthplace": None},
            {"name": "Pablo Carreno Busta", "pid": "A008", "rank": 8, "birthdate": "1991-07-12", "birthplace": "Gijon, Spain"},
            {"name": "Roberto Bautista Agut", "pid": "A010", "rank": 9, "birthdate": "1988-04-14", "birthplace": "Castellon, Spain"}]

    assert spain_1_result["players"] == [  {"name": "Rafael Nadal", "pid": "A002", "rank": 1, "birthdate": "1986-06-03", "birthplace": "Manacor, Spain"}]


@pytest.mark.usefixtures("test_db")
def test_country_under_5_players():

    sui_result = server.best_national_players("SUI")

    assert sui_result["players"] == [{"name": "Roger Federer", "pid": "A003", "rank": 4, "birthdate": "1981-08-08", "birthplace": "Basel, Switzerland"}]


@pytest.mark.usefixtures("test_db")
def test_no_players_country():

    unknown_country = "unknown"

    with pytest.raises(ToolError):
        server.best_national_players(unknown_country)


@pytest.mark.usefixtures("test_db")
def test_invalid_num_players_input():

    with pytest.raises(ToolError):
        server.best_national_players("ESP", 55)

    with pytest.raises(ToolError):
        server.best_national_players("ESP", -1)

    with pytest.raises(ToolError):
        server.best_national_players("Unknown", 0)


@pytest.mark.usefixtures("test_db")
def test_no_currently_ranked_players():

    with pytest.raises(ToolError):
        server.best_national_players("GBR")

