from __future__ import annotations

import json


def markdown_table(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    headers = params.get("headers") or []
    rows = params.get("rows") or params.get("rows_json") or []
    if isinstance(headers, str):
        headers = [h.strip() for h in headers.split(",") if h.strip()]
    if isinstance(rows, str):
        try:
            rows = json.loads(rows)
        except Exception:
            return "rows must be a JSON array string."
    if not isinstance(headers, list) or not headers:
        return "Missing headers."
    if not isinstance(rows, list):
        return "rows must be an array."
    def esc(x):
        return str(x).replace("|", "\\|").replace("\n", " ")
    out = ["| " + " | ".join(esc(h) for h in headers) + " |"]
    out.append("| " + " | ".join("---" for _ in headers) + " |")
    for r in rows[:100]:
        if isinstance(r, dict):
            row = [r.get(h, "") for h in headers]
        elif isinstance(r, list):
            row = list(r) + [""] * max(0, len(headers)-len(r))
            row = row[:len(headers)]
        else:
            row = [r] + [""] * (len(headers)-1)
        out.append("| " + " | ".join(esc(c) for c in row) + " |")
    return "\n".join(out)


TOOL = {
    "name": "markdown_table",
    "description": "Build a Markdown table from headers and rows.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "headers": {"type": "ARRAY", "items": {"type": "STRING"}, "description": "Column headers"},
            "rows": {"type": "STRING", "description": "JSON array of rows (each row array or object)"},
        },
        "required": ["headers", "rows"],
    },
    "handler": markdown_table,
}
