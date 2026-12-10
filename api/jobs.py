"""GET /jobs?city=Pune&q=analyst[&fresher_only=false] -> JSON list, newest first.
Local: python api/jobs.py  (serves http://localhost:8000/jobs). On Vercel this file is the function."""
import json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from jobfeed.feed import load, search

JOBS = load()  # ponytail: loaded once at startup; 325 rows, no DB needed

class handler(BaseHTTPRequestHandler):  # Vercel's Python runtime looks for this exact name
    def do_GET(self):
        u = urlsplit(self.path)
        if u.path.rstrip("/") not in ("", "/jobs", "/api/jobs"):
            return self._send(404, {"error": "not found, try GET /jobs?city=Pune&q=analyst"})
        p = {k: v[0] for k, v in parse_qs(u.query).items()}
        fresher = p.get("fresher_only", "true").strip().lower() not in ("false", "0", "no")
        self._send(200, search(JOBS, city=p.get("city"), role_contains=p.get("q"), fresher_only=fresher))

    def _send(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

if __name__ == "__main__":
    print("Serving on http://localhost:8000/jobs")
    HTTPServer(("", 8000), handler).serve_forever()
