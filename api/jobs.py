"""GET /jobs?city=Pune&q=analyst[&fresher_only=false] -> JSON list, newest first. GET / -> search page.
Local: python api/jobs.py  (serves http://localhost:8000). On Vercel this file is the function."""
import json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from jobfeed.feed import load, search

JOBS = load()  # ponytail: loaded once at startup; 325 rows, no DB needed
PAGE = (ROOT / "index.html").read_bytes()
BOOL = {"true": True, "1": True, "yes": True, "false": False, "0": False, "no": False}

class handler(BaseHTTPRequestHandler):  # Vercel's Python runtime looks for this exact name
    def do_GET(self):
        u = urlsplit(self.path)
        path = u.path.rstrip("/")
        if path in ("", "/index.html"):
            return self._send(200, PAGE, "text/html; charset=utf-8")
        if path not in ("/jobs", "/api/jobs"):
            return self._json(404, {"error": "Not found. Try GET /jobs?city=Pune&q=analyst"})
        p = {k: v[0] for k, v in parse_qs(u.query).items()}
        flag = p.get("fresher_only", "true").strip().lower()
        if flag not in BOOL:
            return self._json(400, {"error": f"fresher_only must be true or false, got '{p['fresher_only']}'"})
        try:
            self._json(200, search(JOBS, city=p.get("city"), role_contains=p.get("q"), fresher_only=BOOL[flag]))
        except Exception:
            self._json(500, {"error": "Something went wrong while searching."})

    def _json(self, code, body):
        self._send(code, json.dumps(body).encode(), "application/json")

    def _send(self, code, data, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

if __name__ == "__main__":
    print("Serving on http://localhost:8000  (API: /jobs?city=Pune&q=analyst)")
    HTTPServer(("", 8000), handler).serve_forever()
