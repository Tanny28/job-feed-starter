import json, threading, urllib.error, urllib.request
from http.server import HTTPServer
from jobfeed.feed import load, search, fresher_feed, dedupe

JOBS = load()

def test_real_data_counts():
    assert len(dedupe(JOBS)) == 300          # 25 posts repeated with ?utm_source=feed
    assert all(j["experience"] not in ("2+ years", "3-5 years", "5+ years") for j in fresher_feed(JOBS))

def test_search_city_alias_and_role_case_newest_first():
    r = search(JOBS, city="bangalore", role_contains="DEVELOPER")
    assert r and all(j["city"] == "Bengaluru" and "developer" in j["title"].lower() for j in r)
    assert [j["posted_on"] for j in r] == sorted((j["posted_on"] for j in r), reverse=True)

def test_search_defaults_and_fresher_flag():
    assert len(search(JOBS)) == len(fresher_feed(JOBS))
    assert len(search(JOBS, fresher_only=False)) == 300
    assert search(JOBS, city="Atlantis") == []

def _get(base, path):
    try:
        r = urllib.request.urlopen(base + path)
        return r.status, r.headers["Content-Type"], r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers["Content-Type"], e.read()

def test_http_endpoint():
    from api.jobs import handler
    srv = HTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    try:
        code, _, body = _get(base, "/jobs?city=Pune&q=analyst")
        assert code == 200 and json.loads(body) == search(JOBS, city="Pune", role_contains="analyst")
        code, _, body = _get(base, "/jobs?fresher_only=maybe")
        assert code == 400 and "fresher_only" in json.loads(body)["error"]
        code, _, body = _get(base, "/jobs?fresher_only=FALSE")
        assert code == 200 and len(json.loads(body)) == 300
        code, ctype, body = _get(base, "/")
        assert code == 200 and ctype.startswith("text/html") and b"Fresher" in body
        assert _get(base, "/nope")[0] == 404
    finally:
        srv.shutdown()
