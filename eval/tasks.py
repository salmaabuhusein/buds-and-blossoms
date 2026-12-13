"""The user evaluation's tasks, judging rules and session orders (eval/PLAN.md), shared by materials.py and analyse.py."""
import re

TARGET = 4     # plants asked for per task
MINUTES = 6    # time limit per task
UI = "http://localhost:5173/"

PRACTICE = "You want a shrub that has flowers in autumn. Find one."
TASKS = {
    "1": f"A friend wants to attract hummingbirds to her garden and loves red flowers. Find {TARGET} plants for her.",
    "2": "Your garden has a shady corner under big trees, like a small woodland. You'd like something that "
         f"flowers in spring. Find {TARGET} plants for it.",
    "3": f"You want to attract butterflies, and your favourite colours are blue and purple. Find {TARGET} plants.",
    "4": "You have a hot, sunny bed that you rarely water, and you want yellow flowers there. "
         f"Find {TARGET} plants that can cope with drought.",
}
SETS = {"A": ["1", "2"], "B": ["3", "4"]}
# participant -> [(condition, task set) for block 1, block 2]; PILOT takes the fourth order and is not analysed
ORDERS = {
    "P1": [("baseline", "A"), ("feedback", "B")],
    "P2": [("feedback", "A"), ("baseline", "B")],
    "P3": [("baseline", "B"), ("feedback", "A")],
    "PILOT": [("feedback", "B"), ("baseline", "A")],
}
CONDITION_NAMES = {"baseline": "feedback off", "feedback": "feedback on"}


def url(participant, task, condition):
    return f"{UI}?participant={participant}&task={task}" + ("&feedback=off" if condition == "baseline" else "")


def text(r):
    return (r["description"] + " " + r.get("extra_text", "")).lower()


def light(r, real_only):
    return set(r["sun"]) if not real_only or "sun" not in r["estimated"] else set()


# rule(record, real_only): True if the record meets every condition of the task. Light marked "estimated" counts
# only when real_only is False; a plant that passes only then is "borderline". Same idea as eval/relevance.py.
RULES = {
    "1": lambda r, real: "Red" in r["colors"] and "hummingbird" in text(r),
    "2": lambda r, real: ("Spring" in r["seasons"] and bool({"Partial shade", "Full shade"} & light(r, real))
                          and "woodland" in text(r)),
    "3": lambda r, real: bool({"Blue", "Purple"} & set(r["colors"])) and "butterfl" in text(r),
    "4": lambda r, real: ("Yellow" in r["colors"] and "Full sun" in light(r, real)
                          and re.search(r"drought", text(r)) is not None),
}


def judge(task, record):
    """'suitable', 'borderline' (fails only because the light is estimated) or 'not suitable'."""
    rule = RULES[task]
    if rule(record, True):
        return "suitable"
    return "borderline" if rule(record, False) else "not suitable"
