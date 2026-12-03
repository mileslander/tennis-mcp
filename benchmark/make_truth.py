"""Build truth.json from questions.json by querying the tennis database directly.

    uv run python benchmark/make_truth.py

Uses the same database file the server uses, after bringing it up to date. Questions name fixed
dates, so re-running this on a newer database should leave truth.json unchanged; if it changes,
a question depends on when it is asked, or the pipeline corrected past data.

Before writing anything it checks that each question can be answered:
  - its SQL returns a non-empty answer,
  - every player name it uses matches exactly one player (search_player would be ambiguous otherwise),
  - every tool it lists exists on the server.
"""

import json
import re
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import mcp_tennis  # noqa: E402


def ensure_db() -> Path:
    """Download the database if it's missing or out of date, and wait for it.

    The server does this in the background at startup, and tools fail with "downloading" until
    it's done. Doing it first means a benchmark run never sees that.
    """
    mcp_tennis._refresh_db()
    if mcp_tennis.state.status != "up_to_date" and not mcp_tennis.db_path.exists():
        sys.exit(f"Could not get the tennis database: {mcp_tennis.state.error}")
    return mcp_tennis.db_path


def shape(rows: list[sqlite3.Row], kind: str):
    if kind == "value":
        return rows[0][0] if rows else None
    if kind == "row":
        return dict(rows[0]) if rows else None
    if kind == "column":
        return [r[0] for r in rows]
    raise ValueError(f"unknown shape {kind!r}")


def empty(v) -> bool:
    if v is None or v == []:
        return True
    return isinstance(v, dict) and any(x is None for x in v.values())


def main():
    db = ensure_db()
    questions = json.loads((HERE / "questions.json").read_text())["questions"]
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    built_at = conn.execute("SELECT built_at FROM Metadata").fetchone()[0]

    problems, truth = [], {}
    for q in questions:
        qid = q["id"]
        for tool in q["tools"]:
            if not callable(getattr(mcp_tennis, tool, None)):
                problems.append(f"{qid}: tool {tool!r} not found on the server")

        for name in set(re.findall(r"'([A-Z][a-z]+ [^']+)'", q["sql"])):
            if name in ("ATP Finals",):
                continue
            n = conn.execute("SELECT COUNT(*) FROM Players WHERE name = ? COLLATE NOCASE", (name,)).fetchone()[0]
            if n != 1:
                problems.append(f"{qid}: {name!r} matches {n} players")

        expected = shape(conn.execute(q["sql"]).fetchall(), q["shape"])
        if empty(expected):
            problems.append(f"{qid}: SQL returned no answer")
        truth[qid] = expected

    if problems:
        sys.exit("Not writing truth.json:\n  " + "\n  ".join(problems))

    path = HERE / "truth.json"
    old = json.loads(path.read_text())["answers"] if path.exists() else {}
    path.write_text(json.dumps({"db_built_at": built_at, "answers": truth}, indent=2, ensure_ascii=False) + "\n")

    print(f"Wrote {len(truth)} answers to benchmark/truth.json (db built {built_at})")
    for qid, v in truth.items():
        note = "" if qid not in old or old[qid] == v else f"   CHANGED, was {json.dumps(old[qid], ensure_ascii=False)}"
        print(f"  {qid}: {json.dumps(v, ensure_ascii=False)}{note}")


if __name__ == "__main__":
    main()
