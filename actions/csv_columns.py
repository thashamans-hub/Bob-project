from __future__ import annotations

import csv
from pathlib import Path


def csv_columns(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    path = str(params.get("path") or "").strip()
    if not path:
        return "Missing path."
    p = Path(path).expanduser().resolve()
    if not p.exists() or not p.is_file():
        return f"File not found: {p}"
    try:
        with p.open("r", encoding="utf-8", errors="replace", newline="") as f:
            reader = csv.reader(f)
            row = next(reader, [])
        if not row:
            return "No header/columns found."
        return "\n".join(f"{i+1}. {c}" for i, c in enumerate(row))
    except Exception as e:
        return f"csv_columns error: {e}"


TOOL = {
    "name": "csv_columns",
    "description": "List CSV column headers (first row).",
    "parameters": {
        "type": "OBJECT",
        "properties": {"path": {"type": "STRING", "description": "CSV file path"}},
        "required": ["path"],
    },
    "handler": csv_columns,
}
