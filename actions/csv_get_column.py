from __future__ import annotations

import csv
import io


def csv_get_column(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("csv") or "").strip()
    col = params.get("column") or params.get("name") or params.get("index")
    limit = int(params.get("limit") or 100)
    limit = max(1, min(limit, 1000))
    if not text:
        return "Missing CSV text."
    if col is None or str(col).strip() == "":
        return "Missing column (name or 0-based index)."
    try:
        rows = list(csv.reader(io.StringIO(text)))
    except Exception as e:
        return f"csv_get_column error: {e}"
    if not rows:
        return "No CSV rows."
    header = rows[0]
    idx = None
    s = str(col).strip()
    if s.isdigit() or (s.startswith("-") and s[1:].isdigit()):
        idx = int(s)
    else:
        for i, h in enumerate(header):
            if h.strip().lower() == s.lower():
                idx = i
                break
    if idx is None:
        return "Column not found."
    out = []
    for r in rows[1 : limit + 1]:
        if idx < len(r):
            out.append(r[idx])
    return "\n".join(out) if out else "(no values)"


TOOL = {
    "name": "csv_get_column",
    "description": "Extract one CSV column by name or 0-based index.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "CSV text"},
            "column": {"type": "STRING", "description": "Column name or index"},
            "limit": {"type": "INTEGER", "description": "Max rows"},
        },
        "required": ["text", "column"],
    },
    "handler": csv_get_column,
}
