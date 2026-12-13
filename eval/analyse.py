"""Analysis of the user evaluation (eval/PLAN.md, section 8).

    .venv/bin/python eval/analyse.py --templates      # once: empty CSVs to type the paper forms into
    .venv/bin/python eval/analyse.py                  # after the sessions: P1-P3
    .venv/bin/python eval/analyse.py --participants PILOT

Inputs in data/logs/ (gitignored), next to the session logs <participant>.jsonl:
  answers.csv       participant,task,plant,latin        one row per plant named (latin only if written down)
  ratings.csv       participant,task,ease,confidence    1-5, from the rating sheets
  questionnaire.csv participant,block,q1..q10           all-positive SUS answers 1-5, block 1 or 2
  interview.csv     participant,gardening,looks_up_plants,preferred_part   preferred_part: 1, 2 or none
Outputs: answers_judged.csv (every named plant and its verdict), results.csv (one row per participant and task)
and results.md (the tables, also printed).
"""
import argparse
import csv
import difflib
import hashlib
import json
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Optional

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sessions import summarise  # noqa: E402
from tasks import CONDITION_NAMES, ORDERS, SETS, judge  # noqa: E402

ROOT = HERE.parent
LOGS = ROOT / "data" / "logs"
TEMPLATES = {
    "answers.csv": ["participant", "task", "plant", "latin"],
    "ratings.csv": ["participant", "task", "ease", "confidence"],
    "questionnaire.csv": ["participant", "block"] + [f"q{i}" for i in range(1, 11)],
    "interview.csv": ["participant", "gardening", "looks_up_plants", "preferred_part"],
}


def norm(s):
    return " ".join(re.sub(r"[^a-z0-9]+", " ", (s or "").lower().replace("’", "'").replace("'", "")).split())


def load_records():
    records = [json.loads(l) for l in open(ROOT / "data" / "plants.jsonl", encoding="utf-8") if l.strip()]
    for r in records:  # the same id as indexer/index.py gives
        r["id"] = hashlib.sha1(r["url"].encode()).hexdigest()[:12]
    return {r["id"]: r for r in records}


def read_csv(name):
    path = LOGS / name
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        return [{k: (v or "").strip() for k, v in row.items()} for row in csv.DictReader(f) if any(row.values())]


def load_sessions():
    """(participant, task) -> events. The condition each event was logged with is checked against the plan."""
    sessions = defaultdict(list)
    for path in sorted(LOGS.glob("*.jsonl")):
        for line in path.open(encoding="utf-8"):
            if line.strip():
                e = json.loads(line)
                sessions[(e["participant"], str(e.get("task", "")))].append(e)
    return sessions


def match(plant, latin, shown, opened, records):
    """Records a written-down name refers to: exact name first, then part of a name, then a close spelling;
    plants shown during the task are preferred, which settles most shared common names. Part of a name
    ("honeysuckle" for "Brown's Honeysuckle") counts only if exactly one plant opened in the task has it."""
    q, lat = norm(plant), norm(latin)

    def names(r):
        return [norm(r["name"]), norm(r["scientific_name"])] + [norm(n) for n in r["other_names"]]

    def fits_latin(r):
        return not lat or norm(r["scientific_name"]).startswith(lat)

    pools = ([records[i] for i in shown if i in records], list(records.values()))
    found = [r for r in pools[0] if q in names(r) and fits_latin(r)]
    if found:
        return found, ""
    part = [records[i] for i in opened if i in records and fits_latin(records[i])
            and any(f" {q} " in f" {n} " for n in names(records[i]))]
    if q and len(part) == 1:
        return part, f"read as “{part[0]['name']}”, the only plant opened in the task whose name contains it"
    for pool in pools[1:]:
        found = [r for r in pool if q in names(r) and fits_latin(r)]
        if found:
            return found, ""
    for pool in ([records[i] for i in shown if i in records], list(records.values())):
        by_name = {}
        for r in pool:
            for n in names(r):
                by_name.setdefault(n, []).append(r)
        close = difflib.get_close_matches(q, list(by_name), n=1, cutoff=0.8)
        if close:
            return by_name[close[0]], f"read as “{close[0]}”"
    return [], "no record with this name"


def five(values):
    """min, Q1, median, Q3, max (inclusive quartiles)."""
    v = sorted(x for x in values if x is not None)
    if not v:
        return None
    if len(v) == 1:
        return [v[0]] * 5
    q1, q2, q3 = statistics.quantiles(v, n=4, method="inclusive")
    return [v[0], q1, q2, q3, v[-1]]


def fmt(x):
    if x is None:
        return "–"
    return str(int(x)) if float(x).is_integer() else f"{x:.1f}"


def sus_score(answers):
    """All-positive SUS (Sauro & Lewis, 2011): every item gives answer - 1."""
    return sum(a - 1 for a in answers) * 2.5


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(out)


def num(s) -> Optional[float]:
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--participants", default="P1,P2,P3")
    ap.add_argument("--templates", action="store_true", help="write empty input CSVs (existing files are kept)")
    args = ap.parse_args()
    LOGS.mkdir(parents=True, exist_ok=True)
    if args.templates:
        for name, cols in TEMPLATES.items():
            path = LOGS / name
            if path.exists():
                print("kept", path)
            else:
                path.write_text(",".join(cols) + "\n", encoding="utf-8")
                print("written", path)
        return

    people = [p.strip() for p in args.participants.split(",") if p.strip()]
    unknown = [p for p in people if p not in ORDERS]
    if unknown:
        sys.exit(f"no session order for {', '.join(unknown)} in eval/tasks.py")
    records = load_records()
    sessions = load_sessions()
    answers, ratings = read_csv("answers.csv"), read_csv("ratings.csv")
    questionnaire, interview = read_csv("questionnaire.csv"), read_csv("interview.csv")
    problems = []

    # ---- one row per participant and task ----
    rows, judged = [], []
    for p in people:
        for block, (cond, tset) in enumerate(ORDERS[p], 1):
            for t in SETS[tset]:
                events = sessions.get((p, t))
                logged = sorted({e.get("condition", "") for e in events or []})
                if not events:
                    problems.append(f"{p} task {t} ({CONDITION_NAMES[cond]}): no log")
                elif logged != [cond]:  # e.g. a session page opened without &feedback=off
                    problems.append(f"{p} task {t}: planned {CONDITION_NAMES[cond]}, but logged as "
                                    + ", ".join(CONDITION_NAMES.get(c, c or "no condition") for c in logged))
                log = summarise(events) if events else {}
                if events and not log["finished"]:
                    problems.append(f"{p} task {t}: no “Finish task”, time runs to the last event")
                shown = {i for e in events or [] if e["event"] == "results" for i in e.get("shown", [])}
                opened = {e["id"] for e in events or [] if e["event"] == "open"}
                verdicts = {}  # record id or plant name -> verdict; a plant named twice counts once
                for a in (a for a in answers if a["participant"] == p and a["task"] == t):
                    found, note = match(a["plant"], a.get("latin", ""), shown, opened, records)
                    kinds = sorted({judge(t, r) for r in found})
                    verdict = kinds[0] if len(kinds) == 1 else ("ambiguous" if kinds else "unknown")
                    if verdict == "ambiguous":
                        note = "names " + "; ".join(f"{r['scientific_name']}: {judge(t, r)}" for r in found)
                    key = found[0]["id"] if len(found) == 1 else norm(a["plant"])
                    if key in verdicts:
                        note = (note + "; " if note else "") + "named twice, counted once"
                    if verdict in ("ambiguous", "unknown") or note:
                        problems.append(f"{p} task {t}: “{a['plant']}” {verdict}; {note}".rstrip("; "))
                    verdicts[key] = verdict
                    judged.append({"participant": p, "task": t, "condition": cond, "plant": a["plant"],
                                   "latin": a.get("latin", ""), "record": found[0]["name"] if found else "",
                                   "scientific": "; ".join(sorted({r["scientific_name"] for r in found})),
                                   "verdict": verdict, "note": note})
                rating = next((r for r in ratings if r["participant"] == p and r["task"] == t), {})
                count = lambda v: sum(x == v for x in verdicts.values())  # noqa: E731
                rows.append({
                    "participant": p, "block": block, "condition": cond, "task": t,
                    "minutes": log.get("minutes"), "searches": log.get("searches"),
                    "filter_changes": log.get("filter_changes"), "feedback_updates": log.get("feedback_updates"),
                    "marked_relevant": log.get("marked_relevant"), "named": len(verdicts),
                    "suitable": count("suitable"), "borderline": count("borderline"),
                    "ease": num(rating.get("ease")), "confidence": num(rating.get("confidence")),
                })

    # ---- SUS per participant and condition ----
    sus = {}
    for q in questionnaire:
        if q["participant"] not in people:
            continue
        vals = [num(q.get(f"q{i}")) for i in range(1, 11)]
        if None in vals or not all(1 <= v <= 5 for v in vals):
            problems.append(f"{q['participant']} SUS block {q['block']}: needs ten answers from 1 to 5")
            continue
        cond = ORDERS[q["participant"]][int(q["block"]) - 1][0]
        sus[(q["participant"], cond)] = sus_score([int(v) for v in vals])

    # ---- write and print ----
    with (LOGS / "results.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["participant"])
        w.writeheader()
        w.writerows(rows)
    with (LOGS / "answers_judged.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["participant", "task", "condition", "plant", "latin", "record",
                                          "scientific", "verdict", "note"])
        w.writeheader()
        w.writerows(judged)

    md = ["## All values", table(
        ["Participant", "Block", "Feedback", "Task", "Minutes", "Searches", "Filter changes", "Updates",
         "✓ marked", "Named", "Suitable", "Borderline", "Ease", "Confidence"],
        [[r["participant"], r["block"], "on" if r["condition"] == "feedback" else "off", r["task"],
          fmt(r["minutes"]), fmt(r["searches"]), fmt(r["filter_changes"]),
          fmt(r["feedback_updates"]) if r["condition"] == "feedback" else "–",
          fmt(r["marked_relevant"]) if r["condition"] == "feedback" else "–",
          r["named"], r["suitable"], r["borderline"], fmt(r["ease"]), fmt(r["confidence"])] for r in rows])]

    measures = [("minutes", "Minutes per task"), ("searches", "Searches per task"),
                ("suitable", "Suitable plants per task"), ("ease", "Ease (1–5)"),
                ("confidence", "Confidence (1–5)")]
    summary = []
    for key, label in measures:
        for cond in ("baseline", "feedback"):
            s = five([r[key] for r in rows if r["condition"] == cond])
            n = sum(r[key] is not None for r in rows if r["condition"] == cond)
            summary.append([label, CONDITION_NAMES[cond], n] + ([fmt(x) for x in s] if s else ["–"] * 5))
    for cond in ("baseline", "feedback"):
        s = five([v for (p, c), v in sus.items() if c == cond])
        summary.append(["SUS (0–100)", CONDITION_NAMES[cond], sum(c == cond for _, c in sus)]
                       + ([fmt(x) for x in s] if s else ["–"] * 5))
    md += ["## Five-number summaries per condition",
           table(["Measure", "Condition", "n", "Min", "Q1", "Median", "Q3", "Max"], summary)]

    def mean_of(p, cond, key):
        v = [r[key] for r in rows if r["participant"] == p and r["condition"] == cond and r[key] is not None]
        return sum(v) / len(v) if v else None

    per = []
    for p in people:
        pref = next((i["preferred_part"] for i in interview if i["participant"] == p), "")
        preferred = (CONDITION_NAMES[ORDERS[p][int(pref) - 1][0]] if pref in ("1", "2")
                     else ("no preference" if pref else "–"))
        per.append([p] + [fmt(mean_of(p, c, k)) for k in ("searches", "suitable", "minutes")
                          for c in ("baseline", "feedback")]
                   + [fmt(sus.get((p, "baseline"))), fmt(sus.get((p, "feedback"))), preferred])
    md += ["## Per participant (means over their two tasks per condition)", table(
        ["Participant", "Searches off", "Searches on", "Suitable off", "Suitable on", "Minutes off", "Minutes on",
         "SUS off", "SUS on", "Preferred"], per)]

    def direction(key, better):
        n = 0
        for p in people:
            off, on = mean_of(p, "baseline", key), mean_of(p, "feedback", key)
            if off is not None and on is not None and (on < off if better == "lower" else on > off):
                n += 1
        return n

    sus_better = sum(1 for p in people if sus.get((p, "feedback"), -1) > sus.get((p, "baseline"), 101))
    md += ["## Hypotheses (descriptive)", "\n".join([
        f"- H1 fewer searches with feedback: {direction('searches', 'lower')} of {len(people)} participants",
        f"- H2 more suitable plants with feedback: {direction('suitable', 'higher')} of {len(people)} participants",
        f"- H3 higher SUS with feedback: {sus_better} of {len(people)} participants"])]
    if problems:
        md += ["## To check by hand", "\n".join(f"- {x}" for x in problems)]
    text = "\n\n".join(md) + "\n"
    (LOGS / "results.md").write_text(text, encoding="utf-8")
    print(text)
    print(f"written {LOGS / 'results.csv'}, {LOGS / 'answers_judged.csv'}, {LOGS / 'results.md'}")


if __name__ == "__main__":
    main()
