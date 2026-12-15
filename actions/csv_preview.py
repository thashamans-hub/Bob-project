from __future__ import annotations

import csv
from pathlib import Path


def csv_preview(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    path = str(params.get("path") or params.get("file") or "").strip()
    limit = int(params.get("limit") or 10)
    limit = max(1, min(limit, 50))
    if not path:
        return "Missing path."
    p = Path(path).expanduser().resolve()
    if not p.exists() or not p.is_file():
        return f"File not found: {p}"
    try:
        with p.open("r", encoding="utf-8", errors="replace", newline="") as f:
            reader = csv.reader(f)
            rows = []
            for i, row in enumerate(reader):
                if i >= limit:
                    break
                rows.append(row)
        if not rows:
            return "CSV is empty."
        # format simple
        lines = [f"CSV preview ({min(len(rows),limit)} rows):"]
        for r in rows:
            lines.append(" | ".join(r))
        return "\n".join(lines)
    except Exception as e:
        return f"csv_preview error: {e}"


TOOL = {
    "name": "csv_preview",
    "description": "Preview first rows of a CSV file (read-only, limited).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "path": {"type": "STRING", "description": "Path to CSV file"},
            "limit": {"type": "INTEGER", "description": "Max rows, default 10"},
        },
        "required": ["path"],
    },
    "handler": csv_preview,
}
