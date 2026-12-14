## Evaluation

### Aim and hypotheses
We tested whether relevance feedback (✓/✗ and "Update results") reduces the effort needed to find suitable plants and improves perceived usability. With three participants we compare the conditions descriptively, without significance tests.

| | Hypothesis | Measure |
|---|---|---|
| H1 | With feedback, participants need fewer searches per task. | searches per task (log) |
| H2 | With feedback, participants find more suitable plants. | suitable plants named per task |
| H3 | Usability is rated higher with feedback. | SUS after each condition |

### Method
**Design.** One factor (feedback off/on), within subjects. The baseline is the same interface opened with `?feedback=off`, which hides the ✓/✗ buttons; nothing else differs. Each participant did two tasks in one condition, then two in the other:

| Participant | Part 1 | Part 2 |
|---|---|---|
| P1 | off: T1, T2 | on: T3, T4 |
| P2 | on: T1, T2 | off: T3, T4 |
| P3 | off: T3, T4 | on: T1, T2 |

**Tasks.** Each task asked for 4 plants within 6 minutes:
- T1: red flowers that attract hummingbirds;
- T2: a shady woodland corner, flowering in spring;
- T3: blue or purple flowers that attract butterflies;
- T4: yellow flowers for a hot, sunny bed that is rarely watered.

A named plant counts as suitable if its record meets every condition of the task: colour, season and light, using real values only, not estimated ones, plus a key word in the description ("hummingbird", "woodland", "butterfl…", "drought"). Of the 1,475 plants, 35, 94, 59 and 116 are suitable for T1–T4.

**Participants and procedure.** Three classmates took part. Two had some gardening experience and one had none; all three look up plants online a few times a year. Each session started with consent and background questions, then a short tour on a practice task. The participant thought aloud while an observer wrote down the plants named. After each task, participants rated "This task was easy" and "I am confident my plants fit the description" from 1 to 5. After each part they filled in the all-positive version of the SUS (Sauro & Lewis, 2011), and the session ended with a short interview. The interface logged every search, filter change, mark, feedback update and opened plant under the participant's code.

**A discarded first round.** In a first round of sessions, every task ran with feedback on. The run sheet printed the session URLs as plain text, and the feedback-off URLs wrapped onto a second line, so the PDF viewer linked only `…&feedba`. We deleted that data, fixed the run sheet and repeated the study with three new participants. Because the first round's tasks took about a minute, we also raised the target from 2 to 4 plants.

### Results

| Per task (6 per condition) | Feedback off | Feedback on |
|---|---|---|
| Minutes, median (range) | 1.4 (0.7–2.5) | 1.2 (1.0–2.9) |
| Searches, median (total) | 1 (11) | 1 (8) |
| Suitable plants, median (total of 24) | 3.5 (17) | 3.5 (18) |
| Ease, median (lowest) | 5 (3) | 5 (3) |
| Confidence, median (lowest) | 5 (4) | 5 (4) |
| **SUS, median of 3** | **95** | **90** |

| Participant | Searches off / on | Suitable off / on | SUS off / on | Preferred |
|---|---|---|---|---|
| P1 | 3 / 2.5 | 2.5 / 4 | 100 / 90 | off ("simpler") |
| P2 | 1.5 / 0.5 | 2 / 2 | 92.5 / 90 | none ticked; answer says "with feedback" |
| P3 | 1 / 1 | 4 / 3 | 95 / 100 | on |

*Per-participant values are means over the two tasks in each condition.*

H1 holds for 2 of 3 participants, H2 for 1 of 3 and H3 for 1 of 3, so the data shows no consistent effect of feedback. Every task ended well within the time limit, all SUS scores were between 90 and 100, and 20 of the 24 task ratings were 5.

**How feedback was used.** Feedback was applied in 3 of the 6 tasks where it was available:
- **P1** marked ✓ on exactly the four plants they named, in both tasks, and pressed "Update results" only afterwards (in T4 after finishing the task). The ✓ served as a way to mark answers, and the update did not change the plants found. In the interview, P1 said they used it because they felt they "had to".
- **P2** never used it, finding it useful but unnecessary for their searches, which they could navigate easily without it.
- **P3** marked one plant in T1 and updated, and said feedback had steered them towards the correct result. However, all four plants P3 named had already been shown before the update.

**Other observations.**
- In T2, all three participants used filters without typing a query and chose plants from the first page of the alphabetical list. All three named Adam and Eve, which does not meet the woodland condition.
- Comments on the search itself concerned queries about the gardener rather than the plant: P1 noted that the search did not support "rarely water", and P2 found the wording of their last task (T4) hard to understand.

### Discussion
In this study, relevance feedback did not make finding plants faster or more successful, and participants did not rate it as more usable. Three reasons stand out:
- **The tasks were too easy.** Most tasks took under two minutes, and ratings were at the top of the scale. Filters and one query were enough, leaving feedback little to improve.
- **Feedback was rarely used for its purpose.** One participant used ✓ to mark answers, one ignored it, and one used it once without needing it. The ✓/✗ buttons read as "select" rather than "show me more like this". Showing the effect of an update more clearly, for example new plants entering the list, might change that.
- **Our implementation limits what feedback can do.** With a query, feedback only re-ranks plants that already match the query; it adds no new ones.

### Limitations
- **Sample:** three participants, all classmates who know IR, are too few to generalise and are not typical gardeners.
- **Unbalanced order:** two of the three started without feedback, and two of the three did task set A (T1, T2) with feedback. The task sets also differ in difficulty: T2 and T4 produced the fewest suitable plants.
- **Procedure:**
  - The practice page of part 2 was not opened in any session, so P1 and P3, whose feedback part came second, did not get the scripted ✓/✗ demonstration on it.
  - The pilot ran with the faulty run sheet, so the feedback-off condition was never piloted.
- **Judging:** the rules rely on description words and real values. A plant can suit a task without its description saying so (for example, Hummingbird Mint has red flowers but fails T1 because its description does not mention hummingbirds).
- **Ceiling:** SUS and task ratings were at or near their maximum, which hides any difference between the conditions.
