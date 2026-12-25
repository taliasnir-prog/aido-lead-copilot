"""SQLite persistence and read-only synthetic lead queries."""
import csv
import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / "local-data" / "copilot.sqlite3"


class Store:
    def __init__(self, path=DEFAULT_DB):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS leads (
                    id TEXT PRIMARY KEY, day TEXT NOT NULL, status TEXT NOT NULL,
                    priority TEXT NOT NULL, channel TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, session TEXT NOT NULL,
                    role TEXT NOT NULL, content TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, session TEXT NOT NULL,
                    mode TEXT NOT NULL, input_tokens INTEGER NOT NULL,
                    output_tokens INTEGER NOT NULL, status TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP);
            """)
            with (ROOT / "data" / "leads.csv").open(encoding="utf-8", newline="") as f:
                conn.executemany("INSERT OR IGNORE INTO leads VALUES (?,?,?,?,?)",
                                 [(r["id"], r["day"], r["status"], r["priority"], r["channel"])
                                  for r in csv.DictReader(f)])

    @contextmanager
    def connect(self):
        c = sqlite3.connect(self.path, timeout=10)
        c.row_factory = sqlite3.Row
        try:
            with c:
                yield c
        finally:
            c.close()

    def scope(self):
        with self.connect() as c:
            r = c.execute("SELECT MIN(day) AS first, MAX(day) AS last, COUNT(*) AS total FROM leads").fetchone()
        return dict(r)

    def rows(self, start, end):
        if not isinstance(start, str) or not isinstance(end, str):
            raise ValueError("Dates must be strings in YYYY-MM-DD format.")
        a, b = date.fromisoformat(start), date.fromisoformat(end)
        if a.isoformat() != start or b.isoformat() != end or a > b:
            raise ValueError("Use a valid date range (YYYY-MM-DD).")
        if (b - a).days > 366:
            raise ValueError("Range exceeds 366 days.")
        with self.connect() as c:
            return [dict(r) for r in c.execute(
                "SELECT id, day, status, priority, channel FROM leads WHERE day BETWEEN ? AND ? ORDER BY id",
                (start, end))]

    def history(self, session, limit=12):
        with self.connect() as c:
            records = c.execute("SELECT role, content FROM messages WHERE session=? ORDER BY id DESC LIMIT ?",
                                (session, limit)).fetchall()
        return [dict(r) for r in reversed(records)]

    def record(self, session, question, answer, mode, usage, status):
        with self.connect() as c:
            if status == "ok":
                c.executemany("INSERT INTO messages(session, role, content) VALUES (?,?,?)",
                              [(session, "user", question), (session, "assistant", answer)])
            c.execute("INSERT INTO runs(session,mode,input_tokens,output_tokens,status) VALUES (?,?,?,?,?)",
                      (session, mode, usage["input"], usage["output"], status))

    def live_turns_today(self):
        with self.connect() as c:
            return c.execute("SELECT COUNT(*) FROM runs WHERE mode='live' AND date(created_at)=date('now')").fetchone()[0]
