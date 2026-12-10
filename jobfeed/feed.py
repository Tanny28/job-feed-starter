"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
DATA = Path(__file__).resolve().parent.parent / "data" / "jobs.json"
TRACKING = ("utm_", "fbclid", "gclid", "ref")

def load(path=DATA):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join(city.split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def canonical_url(url):
    """Lower-case host, drop tracking params (utm_*, fbclid...) and trailing slash."""
    s = urlsplit(url.strip())
    q = urlencode([(k, v) for k, v in parse_qsl(s.query) if not k.lower().startswith(TRACKING)])
    return urlunsplit((s.scheme.lower(), s.netloc.lower(), s.path.rstrip("/"), q, ""))

def _key(j):
    return (j["company"].strip().lower(), j["title"].strip().lower(),
            normalize_city(j["city"]), canonical_url(j.get("url", "")))

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city + link), ignoring case and tracking params.
    The link is part of the key: in the data, different posts (other experience/date) share company+title+city."""
    seen, out = set(), []
    for j in jobs:
        k = _key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter by city (aliases/case ignored) and title substring (case ignored). Newest first."""
    pool = fresher_feed(jobs) if fresher_only else [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if city and city.strip():
        want = normalize_city(city)
        pool = [j for j in pool if j["city"] == want]
    if role_contains and role_contains.strip():
        needle = role_contains.strip().lower()
        pool = [j for j in pool if needle in j["title"].lower()]
    return sorted(pool, key=lambda j: (j["posted_on"], j["id"]), reverse=True)
