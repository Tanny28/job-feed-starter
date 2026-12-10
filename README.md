# job-feed-starter (practice repo for a hiring task)

[![tests](https://github.com/Tanny28/job-feed-starter/actions/workflows/tests.yml/badge.svg)](https://github.com/Tanny28/job-feed-starter/actions/workflows/tests.yml)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed and searches it.

**Live page:** https://job-feed-starter-fawn.vercel.app  
**Live API:** https://job-feed-starter-fawn.vercel.app/jobs?city=Pune&q=analyst

## Run

```bash
pip install pytest && pytest -q      # 7 passed
python api/jobs.py                   # page: http://localhost:8000   API: /jobs?city=Pune&q=analyst
```

## API

`GET /jobs` returns a JSON list, newest first.

| param | meaning |
|---|---|
| `city` | city name; aliases and case ignored (`bangalore` -> Bengaluru) |
| `q` | case-insensitive substring of the job title |
| `fresher_only` | `true` (default) or `false`; anything else -> `400` with a message |

Errors are JSON `{"error": "..."}`: `400` for a bad parameter, `404` for an unknown path.

## Layout

- `jobfeed/feed.py`: cleaning, fresher filter, `search()`
- `api/jobs.py`: stdlib HTTP handler (same file runs locally and as a Vercel function)
- `index.html`: mobile-first page (city filter + search box) that calls `/jobs`
- `tests/`: original tests (untouched) + `test_search.py`; CI runs them on every push

Deploy: `vercel --prod` from this folder (no dependencies).

See `NOTES.md` for what broke and what changed.
