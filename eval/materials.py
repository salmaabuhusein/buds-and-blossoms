"""Printable session packs for the user evaluation: eval/materials/<participant>.html, one per participant.

    .venv/bin/python eval/materials.py      # then open a file in Chrome and print it (A4)

Each pack holds, in the order of use: the run sheet with script and URLs (for you), consent and background,
then per block the task cards, answer sheets (for the observer), ratings and SUS, and finally the interview sheet.
"""
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tasks import CONDITION_NAMES, MINUTES, ORDERS, PRACTICE, SETS, TARGET, TASKS, url  # noqa: E402

OUT = Path(__file__).resolve().parent / "materials"

SUS = [  # all-positive SUS (Sauro & Lewis, 2011), "website" replaced by "search engine"
    "I think that I would like to use this search engine frequently.",
    "I found the search engine to be simple.",
    "I thought the search engine was easy to use.",
    "I think that I could use the search engine without the support of a technical person.",
    "I found the various functions in the search engine were well integrated.",
    "I thought there was a lot of consistency in the search engine.",
    "I would imagine that most people would learn to use the search engine very quickly.",
    "I found the search engine very intuitive.",
    "I felt very confident using the search engine.",
    "I could use the search engine without having to learn anything new.",
]

SCRIPT = {
    "consent": "Thank you for helping us. Taking part is voluntary and you can stop at any time. The search engine "
               "records what you do (searches, clicks, marks) under a code, not your name. We use the data only "
               "for our course report. It takes about 35 minutes.",
    "tour": "This is Buds & Blossoms, a search engine for 1,475 plants from three gardening websites. Type words "
            "in the search box, narrow the results with the filters on the left, switch between the table and "
            "the grid, and click a plant's name to open its page on the original site. Values marked "
            "“estimated” were guessed from similar plants.",
    "feedback": "In this part you can also tell the search engine which results are good. Click ✓ next to a "
                "plant that fits what you want and ✗ next to one that doesn't, then press “Update "
                "results”. The list then shows more plants like your ✓ ones and drops the ✗ ones; "
                "“Also looking for” shows what it added. A new search starts over. Using it is up to you.",
    "tasks": f"Each task is on a card. Say each plant's name aloud when you choose it, and we'll write it down. "
             f"Please think aloud while you search. Stop when you have {TARGET} plants or when I say time is up, "
             f"then press “Finish task” at the bottom right. There are no wrong answers: we are testing "
             f"the search engine, not you.",
    "help": "Do what you would do at home.",
    "stop": "Time's up. Please press “Finish task”.",
}

CSS = """
@page { size: A4; margin: 16mm; }
* { box-sizing: border-box; }
body { margin: 0; color: #26302a; font: 11pt/1.45 "DM Sans", system-ui, sans-serif; background: #fff; }
.page { break-after: page; padding: 0; }
.page:last-child { break-after: auto; }
h1, h2, h3 { font-family: "Playfair Display", Georgia, serif; color: #26302a; margin: 0 0 6px; }
h1 { font-size: 20pt; } h2 { font-size: 15pt; margin-top: 14px; } h3 { font-size: 12pt; margin-top: 12px; }
.code { float: right; font: 600 11pt "DM Sans", sans-serif; color: #7a3a5c; border: 1.5px solid #7a3a5c;
        border-radius: 6px; padding: 2px 10px; }
.who { color: #716f69; font-size: 9.5pt; text-transform: uppercase; letter-spacing: .06em; margin-bottom: 4px; }
table { width: 100%; border-collapse: collapse; margin: 6px 0 10px; }
th, td { border-bottom: 1px solid #e3dfd7; text-align: left; vertical-align: top; padding: 5px 6px; }
th { font-size: 9.5pt; color: #716f69; font-weight: 600; }
.url { font: 8.5pt ui-monospace, Menlo, monospace; white-space: nowrap; }  /* a wrapped URL gets linked only up to the break */
a.url { color: inherit; text-decoration: none; }
.say { border-left: 3px solid #7a3a5c; background: #f8f1f4; padding: 6px 10px; margin: 6px 0; }
.box { display: inline-block; width: 12px; height: 12px; border: 1.2px solid #26302a; margin-right: 6px;
       vertical-align: -1px; }
.card { border: 2px solid #26302a; border-radius: 10px; padding: 18px 22px; margin: 0 0 14px; min-height: 70mm; }
.card .n { font: 600 10pt "DM Sans", sans-serif; color: #7a3a5c; text-transform: uppercase; letter-spacing: .08em; }
.card p { font: 500 17pt/1.4 "Playfair Display", Georgia, serif; margin: 10px 0 0; }
.lines td { height: 9mm; }
.scale td, .scale th { text-align: center; }
.scale td:first-child, .scale th:first-child { text-align: left; width: 58%; }
.notes { border: 1px solid #e3dfd7; border-radius: 6px; min-height: 40mm; padding: 6px 8px; color: #716f69; }
.small { font-size: 9.5pt; color: #716f69; }
"""

FONTS = ('<link href="https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400..700&'
         'family=Playfair+Display:wght@500;600&display=swap" rel="stylesheet">')


def scale_table(items, left="", numbered=False):
    head = "".join(f"<th>{i}</th>" for i in range(1, 6))
    rows = "".join(
        f"<tr><td>{f'{n}. ' if numbered else ''}{escape(t)}</td>" + "<td><span class='box'></span></td>" * 5 + "</tr>"
        for n, t in enumerate(items, 1))
    return (f"<table class='scale'><tr><th>{left}</th>{head}</tr>{rows}</table>"
            "<p class='small'>1 = strongly disagree, 5 = strongly agree. Tick one box per line.</p>")


def run_sheet(p, order):
    rows = []
    for b, (cond, tset) in enumerate(order, 1):
        rows.append(f"<tr><th colspan='4'>Block {b}: {CONDITION_NAMES[cond]}, task set {tset}</th></tr>")
        steps = [("Practice", url(p, 0, cond), "2 min", "tour" + (" + feedback demo" if cond == "feedback" else ""))]
        steps += [(f"Task {t}", url(p, t, cond), f"{MINUTES} min", "then ratings") for t in SETS[tset]]
        steps += [(f"SUS part {b}", "", "2 min", "paper form")]
        for name, u, time, note in steps:
            link = f"<a class='url' href='{escape(u)}'>{escape(u)}</a>" if u else ""  # a real link, not left to the viewer
            rows.append(f"<tr><td>{name}</td><td>{link}</td><td>{time}</td><td>{note}</td></tr>")
    say = "".join(f"<h3>{title}</h3><div class='say'>{escape(SCRIPT[key])}</div>" for title, key in [
        ("Consent (read aloud)", "consent"), ("Tour, at the start of each block", "tour"),
        ("Feedback demo, only before the feedback block", "feedback"), ("Before the first task", "tasks"),
        ("If asked for help during a task", "help"), (f"At {MINUTES}:00", "stop")])
    return f"""<section class='page'><span class='code'>{p}</span><div class='who'>For the experimenter</div>
<h1>Run sheet</h1>
<p>Date: ____________ &nbsp; Experimenter: ____________ &nbsp; Observer: ____________</p>
<h3>Before the participant arrives</h3>
<p><span class='box'></span>API and UI running (<span class='url'>uvicorn backend.app:app --port 8000</span>,
<span class='url'>npm run dev</span>) &nbsp;<span class='box'></span>Chrome maximised, zoom 100%, no other tabs
&nbsp;<span class='box'></span>pack printed &nbsp;<span class='box'></span>timer ready</p>
<h3>Order (open each URL on a fresh page, right before the step)</h3>
<table><tr><th>Step</th><th>URL</th><th>Time</th><th>Note</th></tr>{''.join(rows)}</table>
<p class='small'>Interview at the end (3 min). Afterwards check that <span class='url'>data/logs/{p}.jsonl</span>
exists, and type the answers, ratings and SUS into the CSV files in <span class='url'>data/logs/</span>
(see <span class='url'>eval/analyse.py</span>).</p>
</section>
<section class='page'><span class='code'>{p}</span><div class='who'>For the experimenter</div>
<h1>Script</h1>{say}
<p class='small'>Do not help during a task, and use the same words with every participant. The observer writes
each plant's name as shown; if the same name appears with different Latin names, also write the Latin name.</p>
</section>"""


def consent(p):
    return f"""<section class='page'><span class='code'>{p}</span><div class='who'>For the participant</div>
<h1>Buds &amp; Blossoms: user study</h1>
<p>We are testing a plant search engine built for the Information Retrieval course. You will do a short practice
and four search tasks in two parts, then answer a few questions. It takes about 35 minutes.</p>
<ul><li>Taking part is voluntary, and you can stop at any time without giving a reason.</li>
<li>The search engine records what you do (searches, clicks, marks) under the code {p}. Your name is not stored
with your answers.</li>
<li>The data is used only for our course report, in anonymous form.</li>
<li>We are testing the search engine, not you. There are no wrong answers.</li></ul>
<p><span class='box'></span>I have read this and agree to take part. &nbsp;&nbsp; Date: ____________</p>
<h2>About you</h2>
<p>How much gardening experience do you have?<br>
<span class='box'></span>None &nbsp;&nbsp;<span class='box'></span>Some &nbsp;&nbsp;<span class='box'></span>A lot</p>
<p>How often do you look up plants or flowers online?<br>
<span class='box'></span>Never &nbsp;&nbsp;<span class='box'></span>A few times a year &nbsp;&nbsp;
<span class='box'></span>Monthly &nbsp;&nbsp;<span class='box'></span>Weekly or more</p>
</section>"""


def cards(p, cond, tset, block):
    out = [f"<div class='card'><div class='n'>Practice, part {block}</div><p>{escape(PRACTICE)}</p></div>"]
    out += [f"<div class='card'><div class='n'>Task {t}</div><p>{escape(TASKS[t])}</p></div>" for t in SETS[tset]]
    return (f"<section class='page'><span class='code'>{p}</span><div class='who'>For the participant: "
            f"cut or fold, show one card at a time</div>{''.join(out)}</section>")


def answer_sheet(p, cond, t, block):
    lines = "".join(f"<tr><td style='width:8mm'>{i}</td><td></td><td style='width:40mm'></td></tr>"
                    for i in range(1, TARGET + 3))
    return f"""<section class='page'><span class='code'>{p}</span><div class='who'>For the observer</div>
<h1>Task {t}: answers</h1>
<p class='small'>Part {block}, {CONDITION_NAMES[cond]}. {escape(TASKS[t])}</p>
<table class='lines'><tr><th>#</th><th>Plant name, as shown</th><th>Latin name if ambiguous</th></tr>{lines}</table>
<p><span class='box'></span>reached {TARGET} plants &nbsp;&nbsp;<span class='box'></span>time up at {MINUTES}:00
&nbsp;&nbsp;<span class='box'></span>gave up</p>
<h3>Notes: what they say and do (queries, filters, ✓/✗, hesitations)</h3><div class='notes'></div>
</section>"""


def ratings(p, tset, block):
    parts = "".join(f"<h3>After task {t}</h3>" + scale_table(
        ["This task was easy.", "I am confident my plants fit the description."]) for t in SETS[tset])
    return f"""<section class='page'><span class='code'>{p}</span><div class='who'>For the participant</div>
<h1>Part {block}: your ratings</h1><p>Fill in each block right after its task.</p>{parts}</section>"""


def sus(p, block):
    return f"""<section class='page'><span class='code'>{p}</span><div class='who'>For the participant</div>
<h1>Part {block}: the search engine you just used</h1>
<p>Please answer about the version of the search engine you used in part {block}. Go with your first reaction.</p>
{scale_table(SUS, numbered=True)}</section>"""


def interview(p):
    qs = ["Which part did you prefer, part 1 or part 2? Why?",
          "Did you use ✓/✗ and “Update results”? When, or why not?",
          "What was confusing?", "What was missing, or what would you change?"]
    body = "".join(f"<h3>{escape(q)}</h3><div class='notes' style='min-height:38mm'></div>" for q in qs)
    return f"""<section class='page'><span class='code'>{p}</span><div class='who'>For the observer</div>
<h1>Interview</h1>
<p>Preferred: <span class='box'></span>part 1 &nbsp;&nbsp;<span class='box'></span>part 2 &nbsp;&nbsp;
<span class='box'></span>no preference</p>{body}</section>"""


def pack(p, order):
    pages = [run_sheet(p, order), consent(p)]
    for block, (cond, tset) in enumerate(order, 1):
        pages.append(cards(p, cond, tset, block))
        pages += [answer_sheet(p, cond, t, block) for t in SETS[tset]]
        pages += [ratings(p, tset, block), sus(p, block)]
    pages.append(interview(p))
    return (f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><title>Session pack {p}</title>{FONTS}"
            f"<style>{CSS}</style></head><body>{''.join(pages)}</body></html>")


def main():
    OUT.mkdir(exist_ok=True)
    for p, order in ORDERS.items():
        (OUT / f"{p}.html").write_text(pack(p, order), encoding="utf-8")
        print("written", OUT / f"{p}.html")


if __name__ == "__main__":
    main()
