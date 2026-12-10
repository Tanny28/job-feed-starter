# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed and searches it.

## Run

```bash
pip install pytest && pytest -q      # 7 passed
python api/jobs.py                   # http://localhost:8000/jobs?city=Pune&q=analyst
```

## API

`GET /jobs` returns a JSON list, newest first.

| param | meaning |
|---|---|
| `city` | city name; aliases and case ignored (`bangalore` -> Bengaluru) |
| `q` | case-insensitive substring of the job title |
| `fresher_only` | default `true`; pass `false` for all posts |

**Live:** https://job-feed-starter-fawn.vercel.app/jobs?city=Pune&q=analyst

Deploy: `vercel --prod` from this folder (no dependencies; `api/jobs.py` is the function, and `/jobs` is rewritten to it).

See `NOTES.md` for what broke and what changed.
