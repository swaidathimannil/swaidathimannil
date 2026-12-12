"""Local preview server that can never serve a stale page.

    python3 scripts/serve.py [port]

`python3 -m http.server` sends no Cache-Control header, so browsers fall back to
heuristic caching and happily re-use an old index.html (which is how a fixed
layout can appear unfixed). This server sends explicit no-store headers for
HTML, CSS and JS, while still allowing long-lived caching for hashed media.
"""
from __future__ import annotations

import http.server
import socketserver
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 4173

REVALIDATE = (".html", ".css", ".js", ".xml", ".txt", ".webmanifest", ".json")
IMMUTABLE = (".avif", ".webp", ".png", ".jpg", ".jpeg", ".ico", ".svg", ".woff2", ".ttf")


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self) -> None:
        path = self.path.split("?")[0].lower()
        if path.endswith(REVALIDATE) or path in ("/", ""):
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
            self.send_header("Pragma", "no-cache")
            self.send_header("Expires", "0")
        elif path.endswith(IMMUTABLE):
            self.send_header("Cache-Control", "public, max-age=31536000, immutable")
        self.send_header("X-Content-Type-Options", "nosniff")
        super().end_headers()

    def log_message(self, fmt: str, *args) -> None:
        sys.stdout.write("%s - %s\n" % (self.address_string(), fmt % args))


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    with Server(("0.0.0.0", PORT), Handler) as httpd:
        print(f"Serving {ROOT} at http://0.0.0.0:{PORT} (no-store for HTML/CSS/JS)")
        httpd.serve_forever()
