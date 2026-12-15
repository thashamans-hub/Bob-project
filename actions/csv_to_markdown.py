from __future__ import annotations

import csv
import io


def csv_to_markdown(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("csv") or "").strip()
    limit = int(params.get("limit") or 50)
    limit = max(1, min(limit, 200))
    if not text:
        return "Missing CSV text."
    try:
        rows = list(csv.reader(io.StringIO(text)))
    except Exception as e:
        return f"csv_to_markdown error: {e}"
    if not rows:
        return "No CSV rows found."
    header = [str(c).strip() for c in rows[0]]
    body = rows[1 : limit + 1]
    if not header:
        return "No CSV header found."
    def esc(v):
        return str(v).replace("|", "\\|").replace("\n", " ").strip()
    out = ["| " + " | ".join(esc(h) for h in header) + " |"]
    out.append("| " + " | ".join("---" for _ in header) + " |")
    for r in body:
        r = list(r) + [""] * (len(header) - len(r))
        out.append("| " + " | ".join(esc(c) for c in r[: len(header)]) + " |")
    if len(rows) - 1 > limit:
        out.append(f"\n... ({len(rows)-1-limit} more rows)")
    return "\n".join(out)


TOOL = {
    "name": "csv_to_markdown",
    "description": "Convert CSV text to a markdown table (limited rows).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "CSV text"},
            "limit": {"type": "INTEGER", "description": "Max data rows (default 50)"},
        },
        "required": ["text"],
    },
    "handler": csv_to_markdown,
}
