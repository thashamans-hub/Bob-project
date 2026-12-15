from __future__ import annotations

from pathlib import Path


def file_line_count(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    path = str(params.get("path") or params.get("file") or "").strip()
    if not path:
        return "Missing path."
    p = Path(path)
    if not p.exists() or not p.is_file():
        return f"File not found: {path}"
    try:
        with p.open("r", encoding="utf-8", errors="ignore") as f:
            n = sum(1 for _ in f)
        return f"{p}: {n} lines"
    except Exception as e:
        return f"file_line_count error: {e}"


TOOL = {
    "name": "file_line_count",
    "description": "Count lines in a text file.",
    "parameters": {"type": "OBJECT", "properties": {"path": {"type": "STRING"}}, "required": ["path"]},
    "handler": file_line_count,
}
