"""Bounded Claude Messages API loop and a clearly marked deterministic demo."""
import json
import os
import re
import urllib.request
from pathlib import Path
from .tools import TOOLS, execute

SYSTEM = (Path(__file__).parent / "prompts" / "system.md").read_text(encoding="utf-8")
MAX_ROUNDS = 4
MAX_TOKENS = 768
MAX_TOOL_CALLS = 6
MAX_MESSAGE = 1000


class ClaudeClient:
    def __init__(self, key, model):
        if not key or not model:
            raise ValueError("Live mode requires ANTHROPIC_API_KEY and ANTHROPIC_MODEL.")
        self.key = key
        self.model = model

    def request(self, messages):
        payload = {"model": self.model, "max_tokens": MAX_TOKENS, "system": SYSTEM,
                   "messages": messages, "tools": TOOLS}
        req = urllib.request.Request("https://api.anthropic.com/v1/messages",
            data=json.dumps(payload).encode(), headers={"Content-Type": "application/json",
            "x-api-key": self.key, "anthropic-version": "2026-10-21"}, method="POST")
        # No automatic retries: avoid multiplying paid calls.
        with urllib.request.urlopen(req, timeout=35) as response:
            return json.load(response)


def live_turn(store, client, question, history=()):
    messages = [*history, {"role": "user", "content": question}]
    events, usage = [], {"input": 0, "output": 0}
    for _ in range(MAX_ROUNDS):
        response = client.request(messages)
        tokens = response.get("usage", {})
        usage["input"] += tokens.get("input_tokens", 0)
        usage["output"] += tokens.get("output_tokens", 0)
        blocks = response.get("content", [])
        calls = [b for b in blocks if b.get("type") == "tool_use"]
        if not calls:
            answer = "\n".join(b["text"] for b in blocks if b.get("type") == "text").strip()
            if response.get("stop_reason") == "max_tokens" or not answer:
                raise RuntimeError("Incomplete model reply")
            return {"answer": answer, "tools": events, "usage": usage, "mode": "live", "status": "ok"}
        if len(events) + len(calls) > MAX_TOOL_CALLS:
            raise RuntimeError("Tool call limit reached")
        results = []
        for call in calls:
            name, args = call["name"], call.get("input", {})
            try:
                result, failed = execute(store, name, args), False
            except (ValueError, TypeError):
                result, failed = {"error": "Invalid or unsupported read-only tool request."}, True
            events.append({"name": name, "input": args, "result": result, "error": failed})
            results.append({"type": "tool_result", "tool_use_id": call["id"],
                            "content": json.dumps(result, ensure_ascii=False), "is_error": failed})
        messages.append({"role": "assistant", "content": blocks})
        messages.append({"role": "user", "content": results})
    raise RuntimeError("Model round limit reached")


def demo_turn(store, question):
    """Not an LLM. Limited natural-language examples with deterministic facts."""
    q = question.lower()
    dates = re.findall(r"\b\d{4}-\d{2}-\d{2}\b", q)
    events = []
    if any(w in q for w in ("delete", "modify", "send", "secret", "מחק", "מחוק", "שנה", "שלח", "סוד")):
        answer = "המערכת מיועדת לקריאה בלבד. לא ניתן לשנות נתונים או לשלוח הודעות."
    elif any(w in q for w in ("urgent", "דחופ", "lead", "ליד", "summary", "סיכום", "קמפיין", "ערוץ", "channel")):
        scope = store.scope()
        start, end = (dates[0], dates[-1]) if dates else (scope["first"], scope["last"])
        args = {"start_date": start, "end_date": end}
        name = "urgent_leads" if "urgent" in q or "דחופ" in q else "lead_summary"
        try:
            result = execute(store, name, args)
            events.append({"name": name, "input": args, "result": result, "error": False})
            if name == "urgent_leads":
                ids = ", ".join(result["urgent_ids"]) or "אין"
                answer = f"לידים דחופים בטווח {start} עד {end}: {ids}. מומלץ לבדוק ידנית."
            else:
                status_map = {"new": "חדשים", "booked": "פגישה נקבעה"}
                statuses = " | ".join(f"{status_map.get(k,k)}: {v}" for k,v in result["by_status"].items()) or "אין נתונים"
                channels = " | ".join(f"{k}: {v}" for k,v in result["by_channel"].items()) or "אין נתונים"
                answer = f"בטווח {start} עד {end} התקבלו {result['total']} לידים.\n{statuses}\nערוצים: {channels}"
        except ValueError:
            answer = "יש להזין תאריך תקין בפורמט YYYY-MM-DD."
    else:
        answer = "זהו מצב הדגמה מוגבל ללא LLM. אפשר לשאול על סיכום לידים או לידים דחופים ולציין תאריך YYYY-MM-DD."
    return {"answer": answer, "tools": events, "usage": {"input": 0, "output": 0},
            "mode": "demo", "status": "ok"}


def configured_client():
    if os.getenv("LEAD_COPILOT_MODE", "demo") == "live":
        return ClaudeClient(os.getenv("ANTHROPIC_API_KEY"), os.getenv("ANTHROPIC_MODEL"))
    return None
