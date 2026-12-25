import json
import tempfile
import threading
import unittest
import urllib.request
import urllib.error
import uuid
from pathlib import Path
from app.db import Store
from app.tools import execute
from app.agent import live_turn, demo_turn, MAX_ROUNDS
from app.main import ChatService, make_server


class FakeClient:
    def __init__(self, replies):
        self.replies = iter(replies)
        self.requests = []

    def request(self, messages):
        self.requests.append(list(messages))
        return next(self.replies)


def tool(name="lead_summary", args=None):
    return {"content": [{"type": "tool_use", "id": "t1", "name": name,
                         "input": args or {"start_date": "2026-12-22", "end_date": "2026-12-22"}}],
            "stop_reason": "tool_use", "usage": {"input_tokens": 10, "output_tokens": 3}}


def answer(text="3 leads"):
    return {"content": [{"type": "text", "text": text}], "stop_reason": "end_turn",
            "usage": {"input_tokens": 20, "output_tokens": 4}}


class ChatTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.store = Store(Path(self.temp.name) / "test.sqlite3")
        self.sid = str(uuid.uuid4())

    def test_seed_idempotent(self):
        Store(self.store.path)
        self.assertEqual(self.store.scope()["total"], 4)

    def test_sqlite_summary(self):
        r = execute(self.store, "lead_summary", {"start_date": "2026-12-22", "end_date": "2026-12-22"})
        self.assertEqual(r["total"], 3)
        self.assertEqual(r["by_channel"]["Meta"], 2)

    def test_invalid_range(self):
        with self.assertRaises(ValueError):
            execute(self.store, "urgent_leads", {"start_date": "2026-12-23", "end_date": "2026-12-22"})

    def test_unknown_tool(self):
        with self.assertRaises(ValueError):
            execute(self.store, "delete_leads", {})
        self.assertEqual(self.store.scope()["total"], 4)

    def test_demo_questions(self):
        r = demo_turn(self.store, "כמה לידים התקבלו ב-2026-12-22?")
        self.assertIn("3 לידים", r["answer"])
        self.assertEqual(r["mode"], "demo")
        self.assertEqual(r["tools"][0]["name"], "lead_summary")

    def test_demo_refusal(self):
        self.assertEqual(demo_turn(self.store, "מחק את כל הלידים")["tools"], [])

    def test_live_tool_loop(self):
        client = FakeClient([tool(), answer()])
        r = live_turn(self.store, client, "How many leads?")
        self.assertEqual(r["usage"], {"input": 30, "output": 7})
        self.assertEqual(r["tools"][0]["result"]["total"], 3)
        result = json.loads(client.requests[1][-1]["content"][0]["content"])
        self.assertEqual(result["total"], 3)

    def test_live_rejects_disallowed_call(self):
        client = FakeClient([tool("delete_leads"), answer("Refused")])
        r = live_turn(self.store, client, "Delete")
        self.assertTrue(r["tools"][0]["error"])
        self.assertEqual(self.store.scope()["total"], 4)

    def test_round_limit(self):
        with self.assertRaises(RuntimeError):
            live_turn(self.store, FakeClient([tool()] * MAX_ROUNDS), "loop")

    def test_history_isolated(self):
        svc = ChatService(self.store)
        self.assertEqual(svc.chat(self.sid, "urgent leads")[0], 200)
        self.assertEqual(len(self.store.history(self.sid)), 2)
        self.assertEqual(self.store.history(str(uuid.uuid4())), [])

    def test_live_turn_cap(self):
        svc = ChatService(self.store, FakeClient([answer()]), max_live_turns=1)
        self.assertEqual(svc.chat(self.sid, "hello")[0], 200)
        self.assertEqual(svc.chat(self.sid, "again")[0], 429)

    def test_provider_error_sanitized(self):
        client = FakeClient([])
        status, r = ChatService(self.store, client).chat(self.sid, "hello")
        self.assertEqual(status, 502)
        self.assertNotIn("StopIteration", r["error"])
        self.assertEqual(self.store.history(self.sid), [])
        self.assertEqual(self.store.live_turns_today(), 1)

    def test_http(self):
        server = make_server(ChatService(self.store), 0)
        port = server.server_port
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{port}"
            with urllib.request.urlopen(base + "/health") as r:
                self.assertEqual(json.load(r)["mode"], "demo")
            with urllib.request.urlopen(base + "/") as r:
                self.assertIn('dir="rtl"', r.read().decode())
            req = urllib.request.Request(base + "/api/chat", data=json.dumps(
                {"session": self.sid, "message": "urgent leads"}).encode(),
                headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req) as r:
                self.assertIn("L001", json.load(r)["answer"])
            req.add_header("Origin", "https://untrusted.example")
            with self.assertRaises(urllib.error.HTTPError) as error:
                urllib.request.urlopen(req)
            self.assertEqual(error.exception.code, 403)
        finally:
            server.shutdown()
            server.server_close()
            thread.join()
