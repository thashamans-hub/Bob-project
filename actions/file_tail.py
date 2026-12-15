from __future__ import annotations

from pathlib import Path


def file_tail(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    path = str(params.get("path") or "").strip()
    lines_n = int(params.get("lines") or params.get("limit") or 20)
    lines_n = max(1, min(lines_n, 200))
    if not path:
        return "Missing path."
    p = Path(path).expanduser().resolve()
    if not p.exists() or not p.is_file():
        return f"File not found: {p}"
    try:
        data = p.read_text(encoding="utf-8", errors="replace").splitlines()
        tail = data[-lines_n:]
        return "\n".join(tail) if tail else "(empty file)"
    except Exception as e:
        return f"file_tail error: {e}"


TOOL = {
    "name": "file_tail",
    "description": "Read last N lines of a text file (read-only, limited).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "path": {"type": "STRING", "description": "File path"},
            "lines": {"type": "INTEGER", "description": "Number of lines (default 20, max 200)"},
        },
        "required": ["path"],
    },
    "handler": file_tail,
}
