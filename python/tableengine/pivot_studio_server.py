"""Standalone loopback delivery of a native TableEngine pivot document."""

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path

from .core import TableError, load_document, portable_digest, save_document
from .pivot_studio import PivotSession


def serve_pivot(path, *, dimensions, measures, port=0):
    """Serve an existing native document to one trusted local user.

    A standalone session owns its file. Independent writers require a host
    that supplies transactional save and reopen callbacks through PivotSession.
    """
    path = Path(path)
    document = load_document(path)
    last_saved = portable_digest(document)

    def present():
        current = load_document(path)
        if portable_digest(current) != last_saved:
            raise TableError("STALE_FILE")
        return current

    def save(candidate):
        nonlocal last_saved
        present()
        save_document(candidate, path)
        last_saved = portable_digest(candidate)
        return last_saved

    pivot = PivotSession(
        document, dimensions=dimensions, measures=measures, save=save, reopen=present
    )

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def send_content(self, body, media, status=200):
            if isinstance(body, str):
                body = body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", media)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
                "img-src data:; font-src data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'",
            )
            self.end_headers()
            self.wfile.write(body)

        def authority(self):
            return f"127.0.0.1:{self.server.server_port}"

        def do_GET(self):
            if self.headers.get_all("Host") != [self.authority()]:
                self.send_error(403)
            elif self.path == "/":
                self.send_content(pivot.page(), "text/html; charset=utf-8")
            else:
                asset = pivot.asset(self.path[1:])
                if asset is None:
                    self.send_error(404)
                else:
                    self.send_content(*asset)

        def do_POST(self):
            if (
                self.path != "/"
                or self.headers.get_all("Host") != [self.authority()]
                or self.headers.get_all("Origin") != [f"http://{self.authority()}"]
                or self.headers.get_content_type() != "application/json"
            ):
                self.send_error(403)
                return
            self.connection.settimeout(5)
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 50000:
                    raise TableError("PIVOT_REQUEST_BOUND")
                request = json.loads(self.rfile.read(size))
                if not isinstance(request, dict) or request.get("kind") != "pivot":
                    raise TableError("PIVOT_REQUEST")
                reply = {"ok": True, "model": pivot.command(request.get("command"))}
                self.send_content(
                    json.dumps(reply, allow_nan=False), "application/json"
                )
            except (
                KeyError,
                TypeError,
                AttributeError,
                ValueError,
                TableError,
                TimeoutError,
            ) as error:
                message = (
                    str(error)
                    if isinstance(error, TableError)
                    else "Invalid pivot request."
                )
                self.send_content(
                    json.dumps({"ok": False, "message": message}),
                    "application/json",
                    400,
                )

    return HTTPServer(("127.0.0.1", port), Handler)
