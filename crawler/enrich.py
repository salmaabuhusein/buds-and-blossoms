"""Steps after normalisation: one record per species, then estimates for missing zone and light.

eval/estimates.py measures how accurate the estimates are on records whose real values are known.
"""
import re
import statistics
from collections import Counter, defaultdict

from normalize import COLORS, SEASONS

SUN = ["Full sun", "Partial shade", "Full shade"]


def species_key(r):
    s = r["scientific_name"].replace("‘", "'").replace("’", "'").replace("×", " x ").lower()
    return re.sub(r"\s+", " ", s).strip()


def completeness(r):
    return (not r["description_generated"], r["zone_min"] is not None, bool(r["sun"]), len(r["description"]))


def merge_duplicates(records):
    """Records of the same species from different sources become one record.

    The most complete record leads (name, photo, description, link); colours, seasons and light are combined,
    and the zone range covers all sources. "sources" and "links" list every source, the leading one first.
    """
    groups = defaultdict(list)
    for r in records:
        groups[species_key(r)].append(r)
    out = []
    for group in groups.values():
        group = sorted(group, key=completeness, reverse=True)  # stable: ties keep the crawl order
        lead = {k: v for k, v in group[0].items() if k != "source"}
        lead["sources"] = [r["source"] for r in group]
        lead["links"] = [{"source": r["source"], "url": r["url"]} for r in group]
        lead["other_names"] = list(dict.fromkeys(r["name"] for r in group[1:]
                                                 if r["name"].lower() != lead["name"].lower()))
        if len(group) > 1:
            lead["colors"] = [c for c in COLORS if any(c in r["colors"] for r in group)]
            lead["seasons"] = [s for s in SEASONS if any(s in r["seasons"] for r in group)]
            lead["sun"] = [s for s in SUN if any(s in r["sun"] for r in group)]
            zoned = [r for r in group if r["zone_min"] is not None]
            if zoned:
                lead["zone_min"] = min(r["zone_min"] for r in zoned)
                lead["zone_max"] = max(r["zone_max"] for r in zoned)
            if lead["type"] == "Other":
                lead["type"] = next((r["type"] for r in group if r["type"] != "Other"), "Other")
            lead["family"] = lead["family"] or next((r["family"] for r in group if r["family"]), "")
            # the other sources' texts stay searchable
            texts = [lead["extra_text"]] + [t for r in group[1:] if not r["description_generated"]
                                            for t in (r["description"], r["extra_text"])]
            lead["extra_text"] = " ".join(dict.fromkeys(t for t in texts if t))
        out.append(lead)
    return out


def genus(r):
    words = re.sub(r"^[×x]\s+", "", r["scientific_name"].strip()).split()
    return words[0].capitalize() if words else ""


def estimate_zone(known):
    """Median of the lowest and of the highest zone, rounded half up."""
    return (int(statistics.median(k["zone_min"] for k in known) + 0.5),
            int(statistics.median(k["zone_max"] for k in known) + 0.5))


def estimate_sun(known):
    """Every light value that at least half of the known records have."""
    count = Counter(v for k in known for v in k["sun"])
    return [v for v in SUN if 2 * count[v] >= len(known)]


def estimate_missing(records):
    """Missing zone and light estimated from the other plants of the same genus that have real values.

    Estimated fields are listed in "estimated" with how they were obtained; estimates never feed other estimates.
    """
    by_genus = defaultdict(list)
    for r in records:
        r["estimated"] = {}
        by_genus[genus(r)].append(r)
    real_zone = {id(r) for r in records if r["zone_min"] is not None}
    real_sun = {id(r) for r in records if r["sun"]}
    for r in records:
        g = genus(r)
        if id(r) not in real_zone:
            known = [m for m in by_genus[g] if id(m) in real_zone]
            if known:
                r["zone_min"], r["zone_max"] = estimate_zone(known)
                r["estimated"]["zone"] = note(len(known), g)
        if id(r) not in real_sun:
            known = [m for m in by_genus[g] if id(m) in real_sun]
            sun = estimate_sun(known) if known else []
            if sun:
                r["sun"] = sun
                r["estimated"]["sun"] = note(len(known), g)
    return records


def note(n, g):
    return f"Estimated from {n} other {g} plant{'s' if n > 1 else ''} in this collection"


def enrich(records):
    return estimate_missing(merge_duplicates(records))
