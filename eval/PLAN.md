# User evaluation plan

Three classmates use Buds & Blossoms with and without relevance feedback. The plan follows the report template (lecture 10): aim, hypotheses, variables, design, apparatus, procedure, analysis and limitations.

## 1. Aim
To evaluate the effect of relevance feedback (✓/✗ and "Update results") on the effort needed to find suitable plants and on perceived usability.

## 2. Hypotheses
| | Alternative (H₁) | Null (H₀) |
|---|---|---|
| H1 | With feedback on, participants run fewer searches per task than with it off. | No difference in searches. |
| H2 | With feedback on, participants name more suitable plants within the time limit. | No difference in suitable plants. |
| H3 | SUS is higher for the version with feedback. | No difference in SUS. |

With three participants these are checked descriptively, not with significance tests.

## 3. Variables
- **Independent:** feedback, with two levels: on (`/?participant=…&task=…`) and off (`&feedback=off`, which hides ✓/✗). Nothing else differs.
- **Dependent:**
  - minutes per task;
  - searches;
  - suitable plants named;
  - plants named in total;
  - filter changes, feedback updates and plants marked (on only);
  - ease and confidence ratings after each task (1–5);
  - SUS after each condition;
  - final preference.
- **Control:** the same laptop, Chrome window (maximised, 100% zoom) and collection (1,475 plants); the same scripted instructions, practice task and task cards; a 6-minute limit per task; no help during a task.

## 4. Design
Single factor, within subjects. Each participant does two tasks in one condition, then two in the other. The task sets are A (T1, T2) and B (T3, T4). Each set has one wildlife task and one growing-conditions task, so both conditions get one of each.

| Participant | Block 1 | Block 2 |
|---|---|---|
| P1 | off · A (T1, T2) | on · B (T3, T4) |
| P2 | on · A (T1, T2) | off · B (T3, T4) |
| P3 | off · B (T3, T4) | on · A (T1, T2) |
| PILOT | on · B (T3, T4) | off · A (T1, T2) |

The pilot takes the fourth order. Its data is not analysed, so the main study is unbalanced: 2 of 3 participants start with feedback off, and set A is used with feedback on twice. Say so in the limitations.

**First round discarded.** The first sessions with P1–P3 ran with feedback on in every task. The run sheet printed the URLs as plain text, the feedback-off ones wrapped onto a second line (`…&task=1&feedba` / `ck=off`), and the PDF viewer linked only the first line. The pilot had the same fault. Its data was deleted and the sessions are repeated with new participants. `eval/materials.py` now prints real links that do not wrap.

## 5. Tasks
Read each card aloud and leave it on the table. The participant says each plant's name aloud when they choose it, and the observer writes it on the answer sheet. A task ends when 4 plants are named or after 6 minutes; then the participant presses "Finish task".

**P0, practice (2 min per block, not analysed):** "You want a shrub that has flowers in autumn. Find one."

**T1:** "A friend wants to attract hummingbirds to her garden and loves red flowers. Find 4 plants for her."

**T2:** "Your garden has a shady corner under big trees, like a small woodland. You'd like something that flowers in spring. Find 4 plants for it."

**T3:** "You want to attract butterflies, and your favourite colours are blue and purple. Find 4 plants."

**T4:** "You have a hot, sunny bed that you rarely water, and you want yellow flowers there. Find 4 plants that can cope with drought."

### Judging rules
A named plant counts as suitable if its record meets every condition. Colours, seasons and light use real values only, not ones marked "estimated" (the same rule as `eval/relevance.py`). The text condition is a word in the record's description.

| Task | Rule | Suitable plants in the collection |
|---|---|---|
| T1 | colour Red, and "hummingbird" in the text | 35 |
| T2 | season Spring, real light Partial or Full shade, and "woodland" in the text | 94 |
| T3 | colour Blue or Purple, and "butterfl…" in the text | 59 |
| T4 | colour Yellow, real light Full sun, and "drought" in the text | 116 |

Plants that fail only because their light is estimated are counted separately, as "borderline".

### What to expect
These numbers come from a simulation on the index; check them in the pilot. When the first query names every criterion ("red flowers hummingbirds"), page 1 already holds 35 suitable plants out of 48. In that case feedback has little to add, and both conditions may reach the target very quickly. Differences are more likely when the first query misses a criterion. Feedback can also go wrong: for "dry sunny yellow", marking 2 good plants added "white" to the query and lowered the unseen top 10 from 5 to 3 suitable. The target was 2 at first. In the discarded first round (§4) tasks took about a minute and most ratings were 5, so it was raised to 4 (`TARGET` in `eval/tasks.py`, which the task texts use).

## 6. Apparatus and setup
- One laptop, Chrome, the API (`.venv/bin/uvicorn backend.app:app --port 8000`) and UI (`cd frontend && npm run dev`) running locally.
- Session pages, one per task and loaded fresh each time: `http://localhost:5173/?participant=P1&task=1&feedback=off`. Use `task=0` for practice, and drop `&feedback=off` for the feedback condition.
- Logs go to `data/logs/<participant>.jsonl`. Use the codes P1–P3 and PILOT, never names.
- Printed: one pack per participant, `eval/materials/<participant>.pdf` (P1, P2, P3, PILOT). Each pack holds the run sheet with URLs, the script, consent and background questions, task cards, answer sheets, rating sheets, two SUS forms and the interview sheet. To change the tasks or orders, edit `eval/tasks.py`, run `eval/materials.py` and print the HTML from Chrome.

**Before the first session:**
- [x] Old test log moved to `data/logs/archive/` (only the top level of `data/logs/` is read).
- [x] "Finish task" is now an outlined button at the far right, apart from "Update results".
- [ ] Run the pilot, then apply its changes before P1.
- [ ] Use the packs printed after 13 Dec (links that do not wrap); click a feedback-off link and check that ✓/✗ are hidden.
- [ ] In every session, after the first feedback-off task, check that the last lines of `data/logs/<participant>.jsonl` say `"condition": "baseline"`.

## 7. Procedure (about 35 minutes)
One of you runs the session and reads the script. The other observes, writes the plants named and notes what the participant says and does.

1. **Consent (2 min).** Read: "Taking part is voluntary and you can stop at any time. The search engine records what you do (searches, clicks, marks) under a code, not your name. We use the data only for our course report. It takes about 35 minutes."
2. **Background (2 min).** Ask about gardening experience (none / some / a lot) and how often they look up plants online.
3. **Block 1 (about 15 min).**
   - Short tour on P0: the search box, filters, table/grid, and that names link to the source page.
   - In the feedback condition only, also show ✓/✗ and "Update results": "If you find plants you like, you can mark them and update. You don't have to."
   - Then T-a and T-b, each on a fresh page. Ask them to think aloud.
   - After each task, they rate 1–5: "This task was easy" and "I am confident my plants fit the description".
4. **SUS for block 1 (2 min).**
5. **Block 2 (about 15 min).** Same as block 1 with the other condition: practice, then two tasks with ratings. If block 2 is the feedback condition, show ✓/✗ here for the first time.
6. **SUS for block 2 (2 min).**
7. **Interview (3 min).**
   - Which version did you prefer, and why?
   - When did you use ✓/✗, or why not?
   - What was confusing?
   - What was missing?

Don't help during a task. If asked, say "Do what you would do at home." Use the same wording for every participant.

### SUS
Use the all-positive version of the SUS (Sauro & Lewis, 2011), with "website" replaced by "search engine", answered 1 (strongly disagree) to 5 (strongly agree). It asks the same ten things as the standard SUS (Brooke, 1996), but every item is worded positively, so participants cannot misread a reversed item; Sauro and Lewis found its scores equivalent to the standard version's.
1. I think that I would like to use this search engine frequently.
2. I found the search engine to be simple.
3. I thought the search engine was easy to use.
4. I think that I could use the search engine without the support of a technical person.
5. I found the various functions in the search engine were well integrated.
6. I thought there was a lot of consistency in the search engine.
7. I would imagine that most people would learn to use the search engine very quickly.
8. I found the search engine very intuitive.
9. I felt very confident using the search engine.
10. I could use the search engine without having to learn anything new.

To score it: each item gives answer − 1; add them up and multiply by 2.5. The result is 0–100, where about 68 is average; it is not a percentage.

## 8. Analysis
1. After each session, type the paper forms into the CSV files in `data/logs/` (created by `.venv/bin/python eval/analyse.py --templates`): `answers.csv`, `ratings.csv`, `questionnaire.csv` (SUS) and `interview.csv`.
2. Run `.venv/bin/python eval/analyse.py`. It reads the logs and the CSV files and flags any task whose log does not have the planned condition. It judges every plant named with the rules in §5 (the plants shown in that task settle shared names; part of a name, such as "honeysuckle", counts as the one plant opened in the task whose name contains it; close spellings are matched), scores SUS, and writes `results.csv`, `answers_judged.csv` and `results.md` (the tables below, and a "To check by hand" list) to `data/logs/`. Run it with `--participants PILOT` for the pilot.
3. Make a table of all raw values: 3 participants × 4 tasks, with condition, minutes, searches, suitable plants, ratings and feedback use.
4. Give five-number summaries per condition (6 tasks each) for minutes, searches and suitable plants, plus SUS per participant and condition. Show them as box or dot plots, one pair per measure.
5. Compare each hypothesis descriptively, for example "searches: median 4 on vs 6 off; 2 of 3 participants needed fewer with feedback".
6. Group the observer's notes and interview answers into themes, such as whether feedback was noticed, understood or trusted, and filters versus feedback.

## 9. Limitations
- Three participants is too few for significance tests, and the condition orders are not fully balanced (§4).
- Classmates know IR and are not typical gardeners.
- The task sets differ, and practice from block 1 may carry over into block 2.
- The experimenters built the system, so the scripted wording matters.
- Judging uses only words in the descriptions. A plant can suit a task without its description saying so, and estimated light is excluded.
- Feedback with a query only re-ranks plants that match it; it adds no others. This limits what feedback can do on these tasks.

## 10. Schedule
| Date | Step |
|---|---|
| Thu 11 Dec | Prepare materials; run the pilot (ideally a classmate from another group); adjust the target and wording. |
| Fri 12 – Sat 13 Dec | Sessions P1, P2, P3. |
| Sun 14 Dec | Analysis (§8); write the evaluation and results sections. |
| Mon 15 Dec | Finish the report (max. 10 pages incl. cover) and submit code and report on iCorsi. |
