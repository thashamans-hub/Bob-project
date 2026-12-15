from __future__ import annotations

import csv
import json
from pathlib import Path


def csv_to_json(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    path = str(params.get("path") or "").strip()
    limit = int(params.get("limit") or 20)
    limit = max(1, min(limit, 200))
    if not path:
        return "Missing path."
    p = Path(path).expanduser().resolve()
    if not p.exists() or not p.is_file():
        return f"File not found: {p}"
    try:
        with p.open("r", encoding="utf-8", errors="replace", newline="") as f:
            reader = csv.DictReader(f)
            rows = []
            for i, row in enumerate(reader):
                if i >= limit:
                    break
                rows.append(row)
        return json.dumps(rows, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"csv_to_json error: {e}"


TOOL = {
    "name": "csv_to_json",
    "description": "Convert first rows of a CSV file to JSON (read-only, limited).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "path": {"type": "STRING", "description": "CSV file path"},
            "limit": {"type": "INTEGER", "description": "Max rows (default 20, max 200)"},
        },
        "required": ["path"],
    },
    "handler": csv_to_json,
}
