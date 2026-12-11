# Buds & Blossoms — botanical search

IR course project (USI 2026-27, topic 13: Plants and flowers).

## Layout
| Folder | What |
|---|---|
| `crawler/` | `crawl.py` scrapes 3 sources → `data/plants.jsonl`; `normalize.py` maps each site's vocabulary to one schema; `enrich.py` merges plants found in more than one source and estimates missing zone and light |
| `indexer/` | `inverted.py`: inverted index, BM25 with field weights, word-pair (phrase) bonus, Rocchio; `index.py`: stop list, plural stemming, search, facets, highlighted snippets, paging |
| `backend/` | FastAPI: `GET /api/search` (paged), `GET /api/stats` |
| `data/` | `plants.jsonl`: 1,475 plants from 1,500 crawled records, 500 per source (cached pages in `data/raw/` are not in git) |
| `eval/` | `relevance.py`: offline check of ranking changes (P@10, MAP, search by plant name, simulated feedback) on test queries judged from the records; `estimates.py`: accuracy of the estimated zones and light |
| `report/` | Progress report |
| `frontend/` | React + Vite UI: search, filters, table and grid views, pages of 48, relevance feedback |

Sources: Missouri Botanical Garden Plant Finder, NC State Extension Plant Toolbox, Lady Bird Johnson Wildflower Center.
(Garden.org and Gardenia.net return 403 to automated clients, so they are not crawled.)

## Run
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn backend.app:app --port 8000            # terminal 1
cd frontend && npm install && npm run dev                # terminal 2 -> http://localhost:5173
```

Optional: rebuild `data/plants.jsonl` (it is in git) and check the ranking after changes:

```bash
.venv/bin/python crawler/crawl.py --per-source 500      # ~2 hours first time, cached afterwards
.venv/bin/python eval/relevance.py                      # P@10, MAP, ...; --compare for the settings comparison
```

## User evaluation
Open one task per page load: `http://localhost:5173/?participant=P1&task=1` (add `&feedback=off` for the condition without relevance feedback). The participant presses "Finish task" at the end. Actions are logged to `data/logs/P1.jsonl` (not in git); use codes, not names, as participant ids.

```bash
.venv/bin/python eval/materials.py           # printable session packs -> eval/materials/<participant>.html
.venv/bin/python eval/analyse.py --templates # empty CSVs for the paper forms, in data/logs/
.venv/bin/python eval/analyse.py             # judged answers, SUS, tables -> data/logs/results.md
.venv/bin/python eval/sessions.py            # log summary only -> data/logs/summary.csv
```

The design, tasks, judging rules and schedule are in [eval/PLAN.md](eval/PLAN.md).

## Features
- Results in a table, 48 per page (simple)
- Filtering on flower colour, bloom season, sun, USDA zone, plant type, source (simple)
- Highlighted result snippets (simple)
- User relevance feedback with Rocchio (complex): mark plants ✓/✗, then "Update results". ✓ expands and re-weights the query, ✗ removes the plant. `?feedback=off` in the UI address hides it (evaluation baseline)

Data the sources don't provide is labelled: descriptions written from a plant's attributes show "Generated summary", and zones or light needs estimated from other plants of the same genus show "estimated" (hover for how). Zone and light filters say how many plants they hide because that data is missing.
