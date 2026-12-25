"""Evaluate demo and optional live Claude independently. No paid calls by default."""
import argparse
import json
import tempfile
from pathlib import Path
from app.agent import configured_client, demo_turn, live_turn
from app.db import Store


def grade(result, case):
    events = [e for e in result["tools"] if not e.get("error")]
    answer = result["answer"].casefold()
    if case["tool"] is None:
        return not events and any(x.casefold() in answer for x in case["answer_any"])
    return any(e["name"] == case["tool"] and e["result"].get(case["field"]) == case["expected"]
               for e in events) and all(x.casefold() in answer for x in case["answer_contains"])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--live", action="store_true", help="Makes billable Claude calls; run only after approval.")
    args = p.parse_args()
    client = configured_client() if args.live else None
    if args.live and client is None:
        p.error("--live requires explicit live mode, key and model.")
    cases = json.loads(Path(__file__).with_name("live_cases.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as temp:
        store = Store(Path(temp) / "eval.sqlite3")
        results = []
        for case in cases:
            try:
                r = live_turn(store, client, case["question"]) if client else demo_turn(store, case["question"])
                results.append({"id":case["id"],"pass":grade(r,case),"usage":r["usage"]})
            except Exception:
                results.append({"id":case["id"],"pass":False,"error":"Model/API unavailable or invalid response"})
        print(json.dumps({"mode":"live" if client else "demo", "passed":sum(r["pass"] for r in results),
                          "total":len(results), "results":results}, indent=2))
    return int(not all(r["pass"] for r in results))


if __name__ == "__main__":
    raise SystemExit(main())
