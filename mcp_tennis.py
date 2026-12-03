import os
import sqlite3
import sys
import threading
import urllib.error
import platformdirs
import urllib.request
from contextlib import closing
from datetime import datetime, timezone
from email.utils import formatdate
from pathlib import Path
from datetime import date as Date

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

DB_URL = "https://github.com/mileslander/tennis-data-pipeline/releases/download/db-latest/tennis_data.db"

mcp = MCPServer("Tennis MCP")

db_path = Path(platformdirs.user_cache_dir("mcp-tennis")) / "tennis_data.db"


class DbState:
    """What the background refresh is doing. Written by the refresh thread, read by tools."""

    def __init__(self):
        self.status = "checking"  # checking | downloading | up_to_date | failed
        self.error: str | None = None
        self.bytes_done = 0
        self.bytes_total: int | None = None

    def progress(self) -> str:
        mb = self.bytes_done / 1e6
        if self.bytes_total:
            return f"{mb:.0f}/{self.bytes_total / 1e6:.0f} MB"
        return f"{mb:.0f} MB so far"


state = DbState()


def _log(msg: str):
    print(f"[tennis-mcp] {msg}", file=sys.stderr)  # stdout is the MCP protocol channel


def _refresh_db():
    tmp = db_path.with_suffix(".db.tmp")
    try:
        db_path.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(DB_URL)
        if db_path.exists():
            # Only send the file if it changed since our copy was written.
            req.add_header("If-Modified-Since", formatdate(db_path.stat().st_mtime, usegmt=True))
        with urllib.request.urlopen(req, timeout=60) as resp, open(tmp, "wb") as f:
            state.bytes_total = int(resp.headers.get("Content-Length") or 0) or None
            state.status = "downloading"
            while chunk := resp.read(1 << 20):
                f.write(chunk)
                state.bytes_done += len(chunk)
        os.replace(tmp, db_path)  # atomic swap
        state.status = "up_to_date"
        _log("database updated")
    except urllib.error.HTTPError as e:
        if e.code == 304:
            state.status = "up_to_date"
            _log("database already up to date")
        else:
            state.status, state.error = "failed", f"HTTP {e.code}"
            _log(f"database refresh failed: {e}")
    except Exception as e:
        state.status, state.error = "failed", str(e)
        _log(f"database refresh failed: {e}")
    finally:
        tmp.unlink(missing_ok=True)


def _connect():
    if not db_path.exists():
        if state.status == "failed":
            raise ToolError(
                f"Could not download the tennis database ({state.error}). "
                "Check the internet connection, then restart the server with /mcp."
            )
        raise ToolError(
            f"The tennis database is downloading for the first time ({state.progress()}). "
            "Try again in a minute."
        )
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return closing(conn)


def _freshness(conn) -> dict:
    """How current the data is, plus a notice when it may be missing recent results.

    Matches have no dates, only their tournament's start date, so recency is reported as
    the latest tournament week. Tournaments that week may still be in progress. 
    Reminder that Grand Slams and some Masters Series events are two weeks long.
    """
    built_at, latest_week = conn.execute("SELECT built_at, last_tournament_date FROM Metadata").fetchone()
    built = datetime.fromisoformat(built_at)
    age_days = (datetime.now(timezone.utc) - built).days
    info = {
        "latest_tournament_week": f"week of {latest_week} (tournaments in progress may have partial results)",
        "last_updated": built.strftime("%Y-%m-%d %H:%M UTC"),
    }
    copy = f"This copy was last updated {age_days} days ago (latest tournament week: {latest_week})"

    if state.status == "downloading":
        info["notice"] = (
            f"{copy}. A newer copy is downloading ({state.progress()}), so recent matches may be "
            "missing. Tell the user, and retry shortly for current results."
        )
    elif state.status == "checking":
        info["notice"] = (
            f"{copy}. Still checking for a newer database; retry shortly if recent results are needed."
        )
    elif state.status == "failed":
        info["notice"] = (
            f"Could not check for a newer database ({state.error}). {copy}, so recent matches "
            "may be missing. Tell the user."
        )
    return info

# Walkovers ('W/O') are recorded as wins but were never played, so official records leave them out.
# Retirements and defaults were partly played and do count.
NOT_WALKOVER = "UPPER(TRIM(COALESCE(score, ''))) <> 'W/O'"


def _date_validation(date: str) -> str:
    try:
        parsed = Date.fromisoformat(date).isoformat()
    except ValueError:
        raise ToolError(f"Invalid date {date!r}; use YYYY-MM-DD")

    if parsed > Date.today().isoformat():
        raise ToolError(f"Invalid date {date!r}; Cannot be in the future")

    return parsed


@mcp.tool()
def search_player(name: str) -> dict:
    """Look up a tennis player's player id by full name, e.g. 'Andy Roddick'.

    Returns every player with that name; use the pid with the other tools.
    """
    with _connect() as conn:
        rows = conn.execute(
            "SELECT pid, name FROM Players WHERE name = ? COLLATE NOCASE;", (name,)
        ).fetchall()
        freshness = _freshness(conn)

    if not rows:
        raise ToolError(f"Player {name!r} not found")

    return {"players": [dict(r) for r in rows], **freshness}


@mcp.tool()
def get_player_profile(pid: str) -> dict:
    """Look up a tennis player's profile by player id (get a player's id from search_player)."""

    with _connect() as conn:
        row = conn.execute("SELECT * FROM Players WHERE pid = ?;", (pid,)).fetchone()
        freshness = _freshness(conn)

    if row is None:
        raise ToolError(f"Player {pid!r} not found")

    return {"player": dict(row), **freshness}


@mcp.tool()
def head_to_head(p1_id: str, p2_id: str) -> dict:
    """Career head-to-head record between two players (ATP and WTA), counting matches played
    (walkovers excluded, as in official records). Pass each player's id separately.
    (get a player's id from search_player)"""

    wins_query = f"""SELECT (SELECT COUNT(*) FROM ATPMatches WHERE wid = :w AND lid = :l AND {NOT_WALKOVER})
                          + (SELECT COUNT(*) FROM WTAMatches WHERE wid = :w AND lid = :l AND {NOT_WALKOVER});"""
    name_query = "SELECT name FROM Players WHERE pid = ?;"

    with _connect() as conn:
        names = {}
        for pid in (p1_id, p2_id):
            row = conn.execute(name_query, (pid,)).fetchone()
            if row is None:
                raise ToolError(f"Player {pid!r} not found")
            names[pid] = row["name"]
        p1_wins = conn.execute(wins_query, {"w": p1_id, "l": p2_id}).fetchone()[0]
        p2_wins = conn.execute(wins_query, {"w": p2_id, "l": p1_id}).fetchone()[0]
        freshness = _freshness(conn)

    p1_name, p2_name = names[p1_id], names[p2_id]

    return {
        "players": [
            {"pid": p1_id, "name": p1_name, "wins": p1_wins},
            {"pid": p2_id, "name": p2_name, "wins": p2_wins},
        ],
        "summary": f"{p1_name} {p1_wins}–{p2_wins} {p2_name}",
        **freshness,
    }


@mcp.tool()
def best_national_players(country: str, number_of_players: int = 5) -> dict:
    """Look up a country's best n players, default of 5 with 1 <= n <= 50. Uses standard three letter
    IOC abbreviations for countries, e.g. (GER, ARG). Returns each player's name, player id, ranking, 
    age, and birthplace (if available)"""

    if number_of_players < 1 or number_of_players > 50:
        raise ToolError("Invalid input: number of players must be in [1, 50]")

    query = """SELECT Players.name, Players.pid, Rankings.rank, Players.birthdate, Players.birthplace FROM Players
    INNER JOIN Rankings ON Players.pid = Rankings.pid WHERE nationality = ? AND Rankings.date 
    = (SELECT MAX(date) FROM Rankings) ORDER BY Rankings.rank LIMIT ?;"""

    with _connect() as conn:
        players_list = conn.execute(query, (country.upper(), number_of_players)).fetchall()

        freshness = _freshness(conn)

    if not players_list:
        raise ToolError(f"No ranked players found for {country!r}")

    return {
            "players": [dict(r) for r in players_list],
            **freshness
    }


@mcp.tool()
def current_ranking(pid: str) -> dict:
    """Find the current ranking of a player by player id (get a player's id from search_player)."""

    with _connect() as conn:
        player = conn.execute("SELECT name FROM Players WHERE pid = ?;", (pid,)).fetchone()

        if player is None:
            raise ToolError(f"Player {pid!r} not found")

        rank_row = conn.execute("SELECT rank, points, date FROM Rankings WHERE pid = ? AND date = (SELECT MAX(date) FROM Rankings);", (pid,)).fetchone()

        freshness = _freshness(conn)

    if not rank_row:
        raise ToolError(f"{player['name']} is not in the current rankings")

    return {"pid": pid, "name": player["name"], **rank_row, **freshness}


# Requires historical ranking: https://github.com/mileslander/tennis-data-pipeline/issues/4
@mcp.tool()
def ranking_at_date(pid: str, date: str) -> dict:
    """Find the ranking of a player by player id at a specified date (get a player's id from search_player).
    Accepts dates of the form YYYY-MM-DD. Returns pid, name, rank, ranking points, date, and data freshness. """

    date = _date_validation(date)

    # Check that specified date isn't before data coverage. (Add to documentation as well)

    with _connect() as conn:

        player = conn.execute("SELECT name FROM Players WHERE pid = ?;", (pid,)).fetchone()
        
        if player is None:
            raise ToolError(f"Player {pid!r} not found")

        rank_row = conn.execute("SELECT rank, points, date FROM Rankings WHERE pid = ? AND date = (SELECT MAX(date) FROM Rankings WHERE date <= ?);", (pid, date)).fetchone()

        freshness = _freshness(conn)

    if not rank_row:
        raise ToolError(f"{player['name']} had no ranking at {date}")

    return {"pid": pid, "name": player["name"], **rank_row, **freshness}

# Requires historical ranking: https://github.com/mileslander/tennis-data-pipeline/issues/4
@mcp.tool()
def top_n_players(num_players: int, date: str | None = None, start_ranking: int = 1) -> dict:
    """Look up the top num_players players from specified starting ranking at specified date (YYYY-MM-DD).
    Defaults to start rank of 1 and present rankings. Capped at 100 players. Returns
    name, rank, points, date, nationality, age for each player."""

    if num_players > 100 or num_players < 1:
        raise ToolError("Invalid input: number of players must be in [1, 100]")

    if start_ranking < 1:
            raise ToolError("Invalid input: starting_ranking must be in [1, max(rank)]")

    date_str = "(SELECT MAX(date) FROM Rankings)" 

    if date:
        date = _date_validation(date)
        date_str = "(SELECT MAX(date) FROM Rankings WHERE date <= :d)"

    query = f"""SELECT Rankings.rank, Players.name, Rankings.points, Rankings.date, Players.nationality, Players.birthdate 
    FROM Rankings INNER JOIN Players ON Rankings.pid = Players.pid WHERE Rankings.date = {date_str} AND Rankings.rank >= :r ORDER BY Rankings.rank LIMIT :l;"""

    with _connect() as conn:

        player_rows = conn.execute(query, {'d': date, 'r': start_ranking, 'l': num_players}).fetchall()

        freshness = _freshness(conn)

    if not player_rows:
        raise ToolError(f"No players found from rank {start_ranking} at {date or 'latest ranking date'}")

    return {
        "players": [dict(row) for row in player_rows],
        **freshness,
    }

# Add WTA Support
@mcp.tool()
def recent_matches(pid: str, num_matches: int, date: str | None = None) -> dict:
    """Look ups recent matches on or before date (YYYY-MM-DD) of specified player by player id (get a player's id from search_player).
    Specify number of matches and ending date. Matches are ordered newest first. Defaults to the most recent matches; capped at 100.
    Returns tournament name, tournament date, round, winner name, winner seed, winner rank, loser name, loser seed, loser rank, score, minutes for each match.
    Currently only works for ATP Matches."""

    if num_matches > 100 or num_matches < 1:
        raise ToolError("Invalid input: number of matches must be in [1, 100]")

    if date:
        date = _date_validation(date)

    round_ordering =  """CASE ATPMatches.round WHEN 'F' THEN 1 WHEN 'BR' THEN 2 WHEN '3P' THEN 2 WHEN '3rd/4th' THEN 2 WHEN 'SF' THEN 3 WHEN 'QF' THEN 4 
    WHEN 'R16' THEN 5 WHEN 'R32' THEN 6 WHEN 'R64' THEN 7 WHEN 'R128' THEN 8 WHEN 'R256' THEN 9 ELSE 10 END, ATPMatches.match_num DESC"""

    query = f"""SELECT Tournaments.name as tournament, Tournaments.date, ATPMatches.round, ATPMatches.wname, ATPMatches.wseed, ATPMatches.wrank, 
    ATPMatches.lname, ATPMatches.lseed, ATPMatches.lrank, ATPMatches.score, ATPMatches.minutes FROM ATPMatches INNER JOIN Tournaments on 
    ATPMatches.tourney_id = Tournaments.tid AND Tournaments.tour = 'atp' WHERE (ATPMatches.wid = :p OR ATPMatches.lid = :p) 
    AND (:d is NULL OR Tournaments.date <= :d) AND {NOT_WALKOVER} ORDER BY Tournaments.date DESC, {round_ordering} LIMIT :l;"""

    with _connect() as conn:

        player = conn.execute("SELECT name FROM Players WHERE pid = ?;", (pid,)).fetchone()

        if not player:
            raise ToolError(f"No player found with id {pid!r}; get an id from search_player")

        match_rows = conn.execute(query, {'p': pid, 'd': date, 'l': num_matches}).fetchall()

        freshness = _freshness(conn)

    if not match_rows:
        if date:
            raise ToolError(f"No ATP matches found for {player['name']} on or before {date}")
        raise ToolError(f"No ATP matches found for {player['name']} (only ATP matches are supported so far)")

    return {
        "matches": [dict(match) for match in match_rows],
        **freshness
    }


# @mcp.tool()
# def match_dump(match identifier) -> dict:
#     """Look up a specified match by match id, tournament id (find in search_match). Returns all data available on that match."""


def main():
    threading.Thread(target=_refresh_db, daemon=True).start()
    mcp.run()

if __name__ == "__main__":
    main()
