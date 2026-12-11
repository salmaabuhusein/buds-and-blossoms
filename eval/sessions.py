"""Summarise the evaluation logs (data/logs/<participant>.jsonl) into one row per participant and task.

    .venv/bin/python eval/sessions.py            # table on screen, also written to data/logs/summary.csv

Open the UI as http://localhost:5173/?participant=P1&task=1 (add &feedback=off for the baseline condition).
A task runs from its first "start" event to "Finish task"; without that button, to its last event.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

LOGS = Path(__file__).resolve().parent.parent / "data" / "logs"
COLUMNS = ["participant", "task", "condition", "minutes", "searches", "distinct_queries", "filter_changes",
           "pages_beyond_1", "feedback_updates", "marked_relevant", "marked_not_relevant", "plants_opened", "finished"]


def summarise(events):
    events = sorted(events, key=lambda e: e["t"])
    starts = [e["t"] for e in events if e["event"] == "start"]
    finish = next((e["t"] for e in events if e["event"] == "finish"), None)
    begin = starts[0] if starts else events[0]["t"]
    end = finish or events[-1]["t"]
    searches = [e for e in events if e["event"] == "search" and e.get("how") != "logo"]
    results = [e for e in events if e["event"] == "results"]
    filters = [json.dumps(e.get("filters"), sort_keys=True) for e in results]
    marks = {}
    for e in events:
        if e["event"] == "mark":
            marks[e["id"]] = e["value"]  # the last mark of each plant counts
    return {
        "minutes": round((end - begin) / 60000, 1),
        "searches": len(searches),
        "distinct_queries": len({e["query"].lower() for e in searches if e["query"]}),
        "filter_changes": sum(a != b for a, b in zip(filters, filters[1:])),
        "pages_beyond_1": sum(e.get("page", 1) > 1 for e in results),
        "feedback_updates": sum(e["event"] == "feedback" for e in events),
        "marked_relevant": sum(v == 1 for v in marks.values()),
        "marked_not_relevant": sum(v == -1 for v in marks.values()),
        "plants_opened": len({e["id"] for e in events if e["event"] == "open"}),
        "finished": finish is not None,
    }


def main():
    sessions = defaultdict(list)
    for path in sorted(LOGS.glob("*.jsonl")):
        for line in path.open(encoding="utf-8"):
            if line.strip():
                e = json.loads(line)
                sessions[(e["participant"], e.get("task", ""), e.get("condition", ""))].append(e)
    if not sessions:
        print(f"No logs in {LOGS}")
        return
    rows = [{"participant": p, "task": t, "condition": c, **summarise(ev)} for (p, t, c), ev in sorted(sessions.items())]
    with (LOGS / "summary.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    widths = {c: max(len(c), *(len(str(r[c])) for r in rows)) for c in COLUMNS}
    print("  ".join(c.ljust(widths[c]) for c in COLUMNS))
    for r in rows:
        print("  ".join(str(r[c]).ljust(widths[c]) for c in COLUMNS))
    print(f"\nwritten to {LOGS / 'summary.csv'}")


if __name__ == "__main__":
    main()
