"""Local-only HTTP API. No deployment or third-party web dependencies."""
import json
import os
import uuid
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from .agent import configured_client, demo_turn, live_turn, MAX_MESSAGE
from .db import Store, ROOT

MAX_BODY = 8192
STATIC = {"/": "index.html", "/styles.css": "styles.css", "/app.js": "app.js", "/format.js": "format.js"}
TYPES = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
         ".js": "text/javascript; charset=utf-8"}


def session_id(value):
    if not isinstance(value, str) or str(uuid.UUID(value)) != value:
        raise ValueError("Invalid session")
    return value


class ChatService:
    def __init__(self, store, client=None, max_live_turns=5):
        self.store, self.client = store, client
        self.max_live_turns = max_live_turns
        if not 1 <= max_live_turns <= 20:
            raise ValueError("Live turn limit must be between 1 and 20.")

    @property
    def mode(self):
        return "live" if self.client else "demo"

    def chat(self, session, message):
        session_id(session)
        if not isinstance(message, str) or not message.strip() or len(message) > MAX_MESSAGE:
            return 400, {"error": "יש להזין שאלה באורך 1 עד 1000 תווים."}
        if self.client and self.store.live_turns_today() >= self.max_live_turns:
            return 429, {"error": "מכסת הרצות המודל היומית המקומית נוצלה."}
        try:
            result = live_turn(self.store, self.client, message.strip(), self.store.history(session)) if self.client else demo_turn(self.store, message.strip())
            self.store.record(session, message.strip(), result["answer"], self.mode, result["usage"], "ok")
            return 200, result
        except Exception:
            # Do not expose provider error bodies or credentials to clients.
            self.store.record(session, "", "", self.mode, {"input": 0, "output": 0}, "error")
            return 502, {"error": "המודל או המערכת לא זמינים כרגע. בדקו את ההגדרות והחיבור; לא בוצעה פעולה חיצונית."}


def make_server(service, port=8000):
    class Handler(BaseHTTPRequestHandler):
        def valid_host(self):
            return self.headers.get("Host") in {f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"}

        def send_bytes(self, status, body, content_type):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(body)

        def json(self, status, payload):
            self.send_bytes(status, json.dumps(payload, ensure_ascii=False).encode(), "application/json; charset=utf-8")

        def do_GET(self):
            if not self.valid_host():
                return self.json(403, {"error": "Invalid host"})
            url = urlsplit(self.path)
            if url.path in {"/health", "/api/status"}:
                return self.json(200, {"status": "ok", "mode": service.mode, "data": service.store.scope()})
            if url.path == "/api/history":
                try:
                    sid = session_id(parse_qs(url.query)["session"][0])
                    return self.json(200, {"messages": service.store.history(sid)})
                except (ValueError, KeyError, IndexError):
                    return self.json(400, {"error": "Invalid session"})
            filename = STATIC.get(url.path)
            if filename:
                p = ROOT / "static" / filename
                return self.send_bytes(200, p.read_bytes(), TYPES[p.suffix])
            return self.json(404, {"error": "Not found"})

        def do_POST(self):
            if not self.valid_host():
                return self.json(403, {"error": "Invalid host"})
            if self.headers.get("Origin") not in {None, f"http://127.0.0.1:{self.server.server_port}", f"http://localhost:{self.server.server_port}"}:
                return self.json(403, {"error": "Invalid origin"})
            if self.path != "/api/chat" or self.headers.get_content_type() != "application/json":
                return self.json(400, {"error": "Invalid request"})
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= MAX_BODY:
                    raise ValueError("Invalid size")
                payload = json.loads(self.rfile.read(length))
                if not isinstance(payload, dict):
                    raise ValueError("Invalid payload")
                status, result = service.chat(payload.get("session"), payload.get("message"))
                return self.json(status, result)
            except (ValueError, TypeError, KeyError):
                return self.json(400, {"error": "Invalid request"})

    # Serial server: a single local user and no concurrent paid turns.
    return HTTPServer(("127.0.0.1", port), Handler)


def main():
    service = ChatService(Store(os.getenv("LEAD_COPILOT_DB") or ROOT / "local-data" / "copilot.sqlite3"),
                          configured_client(), int(os.getenv("LIVE_MAX_TURNS_PER_DAY", "5")))
    with make_server(service, int(os.getenv("PORT", "8000"))) as server:
        print(f"Lead Copilot running on http://127.0.0.1:{server.server_port} ({service.mode} mode)", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
