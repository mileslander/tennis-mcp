"""Benchmark: Claude with the tennis MCP server vs Claude with web search, on the same questions.

    uv run python benchmark/run.py                  # both arms, all questions
    uv run python benchmark/run.py --arm mcp        # one arm
    uv run python benchmark/run.py --only s01 c05   # some questions

Each question is asked through headless Claude Code (`claude -p`), so runs bill to your Claude
subscription, not the API. The two arms differ only in their tools:
  mcp: this repo's MCP server, nothing else
  web: WebSearch and WebFetch, nothing else
Answers must follow a JSON schema per question, so they're graded exactly against truth.json.
Measured per question and arm: correctness, time, tokens and API-price cost equivalent.
Each run is saved to benchmark/results/<timestamp>.json.
"""

import argparse
import json
import subprocess
import sys
import tempfile
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from statistics import median

from make_truth import ensure_db

HERE = Path(__file__).resolve().parent
REPO = HERE.parent

# Same instructions for both arms: only the tools differ.
SYSTEM = "Answer the tennis question. Look the facts up with your tools rather than relying on memory."

# Start the repo's own server code with the same Python that runs the benchmark.
MCP_CONFIG = json.dumps({"mcpServers": {"tennis": {
    "command": sys.executable, "args": [str(REPO / "mcp_tennis.py")],
}}})

ARMS = {
    "mcp": ["--mcp-config", MCP_CONFIG, "--tools", "", "--allowedTools", "mcp__tennis__*"],
    "web": ["--tools", "WebSearch,WebFetch", "--allowedTools", "WebSearch,WebFetch"],
}


# ---------- grading ----------

def norm(s) -> str:
    """Lowercase, drop accents and punctuation: 'Jódar,' -> 'jodar'."""
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return " ".join("".join(c if c.isalnum() else " " for c in s).split())


def match(mode: str, got, want) -> bool:
    if mode == "exact":
        return got == want
    if mode.startswith("within:"):  # e.g. "within:5": numbers that sources report slightly differently
        return isinstance(got, (int, float)) and abs(got - want) <= float(mode.split(":")[1])
    if mode == "text":  # the expected name appears in the answer
        return norm(want) in norm(got)
    if mode == "list":
        return isinstance(got, list) and len(got) == len(want) and all(map(match, ["text"] * len(want), got, want))
    if mode == "set":
        return isinstance(got, list) and len(got) == len(want) and all(any(match("text", g, w) for g in got) for w in want)
    raise ValueError(f"unknown match mode {mode!r}")


def grade(q: dict, got, want) -> bool:
    if isinstance(q["match"], dict):
        return isinstance(got, dict) and all(match(m, got.get(k), want[k]) for k, m in q["match"].items())
    return match(q["match"], got, want)


# ---------- asking ----------

def ask(q: dict, arm: str, model: str | None, timeout: int) -> dict:
    """Ask one question in one arm. Returns the answer plus what it took to get it."""
    schema = {"type": "object", "properties": {"answer": q["schema"]}, "required": ["answer"], "additionalProperties": False}
    cmd = ["claude", "-p", q["question"], *ARMS[arm],
           "--strict-mcp-config",              # ignore your own MCP servers
           "--permission-mode", "dontAsk",     # never stop to ask; anything not allowed is denied
           "--append-system-prompt", SYSTEM,
           "--json-schema", json.dumps(schema),
           "--output-format", "stream-json", "--verbose",  # a log of every step, to count tool calls
           "--no-session-persistence"]
    if model:
        cmd += ["--model", model]

    start = time.monotonic()
    with tempfile.TemporaryDirectory() as cwd:  # empty folder: no project CLAUDE.md or settings
        try:
            out = subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True,
                                 text=True, timeout=timeout).stdout
        except subprocess.TimeoutExpired as e:
            out = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
    seconds = time.monotonic() - start

    # Read the log: tool calls from assistant messages, tool errors from their results, totals from the end.
    calls, errors, result = {}, [], {}
    for line in out.splitlines():
        ev = json.loads(line) if line.startswith("{") else {}
        content = ev.get("message", {}).get("content", [])
        if ev.get("type") == "assistant":
            calls.update({b["id"]: b for b in content if b.get("type") == "tool_use" and b["name"] != "StructuredOutput"})
        elif ev.get("type") == "user":
            for b in content:
                if isinstance(b, dict) and b.get("is_error") and b.get("tool_use_id") in calls:
                    call = calls[b["tool_use_id"]]
                    errors.append({"tool": call["name"], "input": call["input"], "error": str(b["content"])[:300]})
        elif ev.get("type") == "result":
            result = ev

    usage = result.get("modelUsage", {}).values()  # per model: includes any helper model Claude Code used
    return {
        "answer": (result.get("structured_output") or {}).get("answer"),
        "seconds": round(seconds, 1),
        "tool_calls": [{"tool": c["name"], "input": c["input"]} for c in calls.values()],
        "tool_errors": errors,
        "input_tokens": sum(u["inputTokens"] + u["cacheCreationInputTokens"] for u in usage),
        "cache_read_tokens": sum(u["cacheReadInputTokens"] for u in usage),
        "output_tokens": sum(u["outputTokens"] for u in usage),
        "cost_usd_equiv": round(result.get("total_cost_usd") or 0, 4),
        "run_error": None if result.get("subtype") == "success" else (result.get("subtype") or "no result (timeout or crash)"),
    }


# ---------- report ----------

def total_tokens(r: dict) -> int:
    return r["input_tokens"] + r["cache_read_tokens"] + r["output_tokens"]


def report(questions: list[dict], arms: list[str], rows: dict):
    print(f"\n{'':<5}" + "".join(f"{arm.upper():^33}" for arm in arms))
    print(f"{'id':<5}" + "".join(f"{'ok':>4} {'secs':>6} {'calls':>5} {'tokens':>8} {'$equiv':>7}" for _ in arms))
    for q in questions:
        line = f"{q['id']:<5}"
        for arm in arms:
            r = rows[q["id"], arm]
            line += f"{'✓' if r['correct'] else '✗':>4} {r['seconds']:>6} {len(r['tool_calls']):>5} {total_tokens(r):>8} {r['cost_usd_equiv']:>7.3f}"
        print(line)

    print("\nSummary")
    for arm in arms:
        rs = [rows[q["id"], arm] for q in questions]
        by = {d: [r for q, r in zip(questions, rs) if q["difficulty"] == d] for d in ("simple", "complex")}
        acc = "  ".join(f"{d} {sum(r['correct'] for r in v)}/{len(v)}" for d, v in by.items() if v)
        print(f"  {arm:<4} accuracy {sum(r['correct'] for r in rs)}/{len(rs)} ({acc})")
        print(f"       time: median {median(r['seconds'] for r in rs):.1f}s, total {sum(r['seconds'] for r in rs):.0f}s")
        print(f"       tokens: median {median(map(total_tokens, rs)):,.0f}, total {sum(map(total_tokens, rs)):,} "
              f"(output {sum(r['output_tokens'] for r in rs):,}); $ equiv {sum(r['cost_usd_equiv'] for r in rs):.2f}")
        errs = sum(len(r["tool_errors"]) for r in rs)
        print(f"       tool calls {sum(len(r['tool_calls']) for r in rs)}, tool errors {errs}")

    print("\nWrong answers")
    for q in questions:
        for arm in arms:
            r = rows[q["id"], arm]
            if not r["correct"]:
                why = f" [{r['run_error']}]" if r["run_error"] else ""
                print(f"  {q['id']} {arm}: {json.dumps(r['answer'], ensure_ascii=False)}, "
                      f"expected {json.dumps(r['expected'], ensure_ascii=False)}{why}")

    errors = [(q["id"], arm, e) for q in questions for arm in arms for e in rows[q["id"], arm]["tool_errors"]]
    if errors:
        print("\nTool errors")
        for qid, arm, e in errors:
            print(f"  {qid} {arm}: {e['tool']}({json.dumps(e['input'])}) -> {e['error']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--arm", choices=["both", *ARMS], default="both")
    ap.add_argument("--only", nargs="+", metavar="ID", help="question ids to run")
    ap.add_argument("--model", help="Claude Code model alias or id (default: your Claude Code default)")
    ap.add_argument("--jobs", type=int, default=4, help="questions to run at once (default 4)")
    ap.add_argument("--timeout", type=int, default=300, help="seconds per question (default 300)")
    args = ap.parse_args()

    questions = json.loads((HERE / "questions.json").read_text())["questions"]
    truth = json.loads((HERE / "truth.json").read_text())["answers"]
    if args.only:
        if unknown := set(args.only) - {q["id"] for q in questions}:
            sys.exit(f"Unknown question ids: {', '.join(sorted(unknown))}")
        questions = [q for q in questions if q["id"] in args.only]
    arms = list(ARMS) if args.arm == "both" else [args.arm]

    if "mcp" in arms:
        ensure_db()  # so the server never answers "still downloading"

    jobs = [(q, arm) for q in questions for arm in arms]
    print(f"Running {len(questions)} questions x {len(arms)} arm(s), {args.jobs} at a time...")
    with ThreadPoolExecutor(args.jobs) as pool:
        results = pool.map(lambda job: ask(*job, args.model, args.timeout), jobs)
    rows = {}
    for (q, arm), r in zip(jobs, results):
        want = truth[q["id"]]
        rows[q["id"], arm] = {"id": q["id"], "arm": arm, "expected": want,
                              "correct": r["run_error"] is None and grade(q, r["answer"], want), **r}

    report(questions, arms, rows)

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    out = HERE / "results" / f"{stamp}.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({"started": stamp, "commit": commit, "model": args.model, "arms": arms,
                               "results": list(rows.values())}, indent=2, ensure_ascii=False) + "\n")
    print(f"\nSaved {out.relative_to(REPO)}")


if __name__ == "__main__":
    main()
