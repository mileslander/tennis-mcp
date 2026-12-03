# Benchmark: MCP server vs web search

Asks Claude the same tennis questions two ways and compares **accuracy, time, and tokens**:

- **mcp**: Claude with this repo's MCP server and no other tools
- **web**: Claude with web search and page fetching (WebSearch, WebFetch) and no other tools

Both sides get the same instructions; only the tools differ.

## Files

- **`questions.json`**: 20 questions. 10 simple ones (one lookup) and 10 complex ones (several lookups, comparisons or arithmetic). Each question names a fixed date or a finished event ("as of 2026-12-03", "the 2026 ATP Finals"), never "current", so its answer stays the same however much newer data arrives. Each has the SQL for its correct answer, the JSON format the answer must come back in, and how it's graded.
- **`make_truth.py`**: runs each question's SQL against the database and writes `truth.json`. It refuses if a question has no data, names a player that matches more than one, or lists a tool the server doesn't have.
- **`truth.json`**: the correct answers.
- **`run.py`**: runs the questions, grades them, prints the comparison, and saves `results/<timestamp>.json`.

## Running

You need the [Claude Code](https://claude.com/claude-code) CLI (`claude`), signed in. Run from the repo root:

```sh
uv run python benchmark/run.py                  # both sides, all questions
uv run python benchmark/run.py --arm mcp        # just one side
uv run python benchmark/run.py --only s08 c01   # some questions
uv run python benchmark/run.py --model sonnet   # another model
```

It runs `claude -p` (headless Claude Code), so runs bill to your Claude subscription, not the API. A full run of both sides takes about 2 minutes at `--jobs 6`. The `$equiv` column is what the run would cost at API prices. It weighs the different token types properly, so it's the best single measure of efficiency.

For each question and side, the report shows correct or not, seconds, tool calls, total tokens, and `$equiv`. Then it prints a summary per side, every wrong answer, and every tool error. The saved JSON also has every tool call with its inputs, plus input, cached and output tokens separately.

The MCP side runs the repo's own `mcp_tennis.py` (your working copy, not the published package) with the same Python as the benchmark. Before running, the script makes sure the server's database is downloaded and up to date, so no tool ever answers "still downloading".

## How the correct answers are checked

The SQL reads the tables directly and never calls the server's code, so a bug in a tool can't leak into the correct answers. The SQL follows official conventions, for example leaving out walkovers.

The web side is also a cross-check on the database. If the web answer disagrees with `truth.json`, look into which one is wrong. If the sources only differ slightly (match durations, for example), grade the question with `within:N`.

## Adding a question for a new feature

Add questions in the same change as the feature:

1. Add an entry to `questions.json`, pinned to a date or a finished event. Ids are `s`/`c` plus a number.
2. Run `uv run python benchmark/make_truth.py` and check the new answer by hand. It flags any existing answer that changed. That shouldn't happen, and if it does, a question depends on the date it's asked or the pipeline corrected past data.
3. Run `uv run python benchmark/run.py --only <id>`.

Grading modes: `exact`, `within:N` (a number within ±N), `text` (the expected name appears in the answer, ignoring case, accents and punctuation), `list` (in order), `set` (any order), or an object mapping each field to a mode.

## Known gaps

- **WTA players** aren't in the `Players` table, so `search_player` can't find them. No WTA questions yet.
- **Rankings** exist only for 2026-08-31 and the latest week.
