"""Offline, read-only lead copilot prototype; synthetic data only."""
from datetime import date

LEADS = [
    {"id": "L001", "date": "2026-12-22", "status": "new", "priority": "urgent"},
    {"id": "L002", "date": "2026-12-22", "status": "new", "priority": "normal"},
    {"id": "L003", "date": "2026-12-22", "status": "booked", "priority": "normal"},
    {"id": "L004", "date": "2026-12-23", "status": "new", "priority": "normal"},
]

def day_rows(rows, day):
    if date.fromisoformat(day).isoformat() != day:
        raise ValueError("Expected YYYY-MM-DD")
    return list({row["id"]: row for row in rows if row["date"] == day}.values())

def summarize(rows, day):
    unique = day_rows(rows, day)
    counts = {}
    for row in unique:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    return {"total": len(unique), "by_status": counts}

def urgent(rows, day):
    return sorted(row["id"] for row in day_rows(rows, day) if row["priority"] == "urgent")

def respond(prompt):
    parts = prompt.strip().lower().split()
    if len(parts) != 2 or parts[0] not in {"summary", "urgent"}:
        return {"status": "refused", "tool": None, "answer": "Read-only assistant. Use summary or urgent with a date."}
    command, day = parts
    try:
        if command == "summary":
            result = summarize(LEADS, day)
            details = ", ".join(f"{k}: {v}" for k, v in result["by_status"].items())
            return {"status": "ok", "tool": "summarize", "answer": f'{result["total"]} leads on {day}. {details}'.strip()}
        ids = urgent(LEADS, day)
        return {"status": "ok", "tool": "urgent", "answer": f"Urgent: {', '.join(ids)}. Please review." if ids else "No urgent leads."}
    except ValueError:
        return {"status": "invalid", "tool": None, "answer": "Use a valid date in YYYY-MM-DD format."}

if __name__ == "__main__":
    import json
    import sys
    print(json.dumps(respond(" ".join(sys.argv[1:]))))
