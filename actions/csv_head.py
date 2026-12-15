from __future__ import annotations

import csv
import io


def csv_head(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("csv") or "").strip()
    n = int(params.get("n") or params.get("limit") or 5)
    n = max(1, min(n, 200))
    if not text:
        return "Missing CSV text."
    try:
        rows = list(csv.reader(io.StringIO(text)))
    except Exception as e:
        return f"csv_head error: {e}"
    if not rows:
        return "(empty csv)"
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    for row in rows[: n + 1]:  # header + n rows
        w.writerow(row)
    return out.getvalue().rstrip("\n")


TOOL = {
    "name": "csv_head",
    "description": "Return header + first N rows of CSV text.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "CSV text"},
            "n": {"type": "INTEGER", "description": "Rows after header (default 5)"},
        },
        "required": ["text"],
    },
    "handler": csv_head,
}
