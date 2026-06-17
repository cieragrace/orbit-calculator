"""
server.py — a tiny web server (Python standard library only) that puts a
web front end on the orbit engine.

It does two jobs:
  1. Serves the web page (index.html) when you open the site in a browser.
  2. Answers data requests at /api/orbit?altitude=408 with JSON, by calling
     the SAME orbit.py engine the command line uses.

This is the "back end" of a full-stack app: the browser (front end) asks this
server for numbers, and this server uses the physics engine to answer.

Run it:
    python server.py
then open http://localhost:8000 in your browser.
"""

import json
import pathlib
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

from orbit import EARTH, Orbit

HERE = pathlib.Path(__file__).parent
PORT = 8000


class Handler(BaseHTTPRequestHandler):
    """Decides what to send back for each web request that comes in."""

    def do_GET(self):
        # Split the requested address into the path ("/api/orbit") and any
        # query options ("altitude=408").
        parsed = urlparse(self.path)

        # ---- 1. The data API: returns JSON numbers ----
        if parsed.path == "/api/orbit":
            params = parse_qs(parsed.query)
            try:
                altitude_km = float(params.get("altitude", ["408"])[0])
            except ValueError:
                return self._send(400, "application/json",
                                  b'{"error": "altitude must be a number"}')

            orbit = Orbit(EARTH, altitude=altitude_km * 1000)
            data = {
                "altitude_km": altitude_km,
                "speed_km_s": round(orbit.velocity() / 1000, 2),
                "period_minutes": round(orbit.period() / 60, 1),
                "escape_km_s": round(orbit.escape_velocity() / 1000, 2),
            }
            return self._send(200, "application/json", json.dumps(data).encode())

        # ---- 2. The web page itself ----
        if parsed.path in ("/", "/index.html"):
            return self._send(200, "text/html", (HERE / "index.html").read_bytes())

        return self._send(404, "text/plain", b"Not found")

    def _send(self, status, content_type, body):
        """A small helper so we don't repeat these four lines everywhere."""
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass  # keep the terminal output clean


if __name__ == "__main__":
    print(f"Orbital Mechanics Calculator running  ->  http://localhost:{PORT}")
    print("Press Ctrl+C to stop.")
    HTTPServer(("", PORT), Handler).serve_forever()
