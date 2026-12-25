"""The model receives only these validated, read-only tools."""
from collections import Counter

DATE_RANGE = {
    "type": "object",
    "properties": {"start_date": {"type": "string"}, "end_date": {"type": "string"}},
    "required": ["start_date", "end_date"], "additionalProperties": False,
}
TOOLS = [
    {"name": "data_scope", "description": "Get first/last date and row count of the synthetic dataset.",
     "input_schema": {"type": "object", "properties": {}, "additionalProperties": False}},
    {"name": "lead_summary", "description": "Count leads by status, channel and priority for an inclusive date range.",
     "input_schema": DATE_RANGE},
    {"name": "urgent_leads", "description": "List urgent synthetic lead IDs for an inclusive date range.",
     "input_schema": DATE_RANGE},
]


def execute(store, name, args):
    if not isinstance(args, dict):
        raise ValueError("Invalid tool input")
    if name == "data_scope" and not args:
        return store.scope()
    if name not in {"lead_summary", "urgent_leads"}:
        raise ValueError("Tool not allowed")
    if set(args) != {"start_date", "end_date"}:
        raise ValueError("Invalid arguments")
    rows = store.rows(args["start_date"], args["end_date"])
    result = dict(args)
    if name == "lead_summary":
        result.update(total=len(rows), by_status=dict(Counter(r["status"] for r in rows)),
                      by_channel=dict(Counter(r["channel"] for r in rows)),
                      by_priority=dict(Counter(r["priority"] for r in rows)))
    else:
        result["urgent_ids"] = [r["id"] for r in rows if r["priority"] == "urgent"]
    return result
