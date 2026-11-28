"""How accurate are the estimated zones and light values? (crawler/enrich.py)

    .venv/bin/python eval/estimates.py

Leave-one-out on records with real values: each value is estimated from the other plants of the same genus,
exactly as enrich.py does for missing values, and compared with the real one. "Other sources" only uses plants
from a different source, which is the situation of the Wildflower Center records (that site has no zones).
"""
import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "crawler"))
from enrich import estimate_sun, estimate_zone, genus  # noqa: E402

ZONES = range(3, 10)  # the zones most records cover; agreement outside them is trivially high


def zone_scores(pairs):
    """pairs: (estimated (min, max), real (min, max)). Share with both ends within one zone, and share of
    "does this plant grow in zone z?" answers (z = 3..9) that the estimate gets right."""
    near = st.mean(abs(e[0] - r[0]) <= 1 and abs(e[1] - r[1]) <= 1 for e, r in pairs)
    agree = st.mean((e[0] <= z <= e[1]) == (r[0] <= z <= r[1]) for e, r in pairs for z in ZONES)
    return f"{len(pairs):4} tested | both ends within 1 zone {near:.0%} | zone filter answers right {agree:.0%}"


def sun_scores(pairs):
    tp = sum(len(set(e) & set(r)) for e, r in pairs)
    fp = sum(len(set(e) - set(r)) for e, r in pairs)
    fn = sum(len(set(r) - set(e)) for e, r in pairs)
    exact = st.mean(set(e) == set(r) for e, r in pairs)
    return f"{len(pairs):4} tested | exact {exact:.0%} | precision {tp / (tp + fp):.0%} | recall {tp / (tp + fn):.0%}"


def main():
    docs = [json.loads(line) for line in open(ROOT / "data" / "plants.jsonl", encoding="utf-8")]
    real_zone = [d for d in docs if d["zone_min"] is not None and "zone" not in d["estimated"]]
    real_sun = [d for d in docs if d["sun"] and "sun" not in d["estimated"]]
    by_genus = defaultdict(lambda: defaultdict(list))
    for d in real_zone:
        by_genus["zone"][genus(d)].append(d)
    for d in real_sun:
        by_genus["sun"][genus(d)].append(d)

    def pairs(field, records, estimate, real, other_sources=False, only=lambda d: True):
        out = []
        for d in records:
            if not only(d):
                continue
            mates = [m for m in by_genus[field][genus(d)] if m is not d
                     and not (other_sources and set(m["sources"]) & set(d["sources"]))]
            est = estimate(mates) if mates else None
            if est:
                out.append((est, real(d)))
        return out

    zone = lambda d: (d["zone_min"], d["zone_max"])  # noqa: E731
    print("Zone")
    print("  same genus, any source   ", zone_scores(pairs("zone", real_zone, estimate_zone, zone)))
    print("  same genus, other sources", zone_scores(pairs("zone", real_zone, estimate_zone, zone, True)))
    median = estimate_zone(real_zone)
    print(f"  baseline: everything {median[0]}-{median[1]}  ", zone_scores([(median, zone(d)) for d in real_zone]))
    print("Light")
    print("  same genus, all records  ", sun_scores(pairs("sun", real_sun, estimate_sun, lambda d: d["sun"])))
    wf = lambda d: "Lady Bird Johnson Wildflower Center" in d["sources"]  # noqa: E731
    print("  Wildflower Center records", sun_scores(pairs("sun", real_sun, estimate_sun, lambda d: d["sun"], only=wf)))
    print(f"Estimated now: zone {sum('zone' in d['estimated'] for d in docs)}, light "
          f"{sum('sun' in d['estimated'] for d in docs)}; still missing: zone "
          f"{sum(d['zone_min'] is None for d in docs)}, light {sum(not d['sun'] for d in docs)}")


if __name__ == "__main__":
    main()
