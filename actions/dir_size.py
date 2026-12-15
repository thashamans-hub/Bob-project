from __future__ import annotations

import os
from pathlib import Path


def dir_size(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    base = str(params.get("path") or params.get("dir") or ".").strip() or "."
    max_files = int(params.get("max_files") or 20000)
    max_files = max(100, min(max_files, 200000))
    p = Path(base)
    if not p.exists():
        return f"Path not found: {base}"
    if p.is_file():
        return f"{p}: {p.stat().st_size} bytes"
    total = 0
    count = 0
    for root, dirs, files in os.walk(p):
        dirs[:] = [d for d in dirs if d not in {"__pycache__", ".git", "node_modules", ".venv", "venv"}]
        for fn in files:
            try:
                total += (Path(root) / fn).stat().st_size
                count += 1
            except Exception:
                pass
            if count >= max_files:
                return f"{p}: {total} bytes, {count} files (limit reached)"
    return f"{p}: {total} bytes, {count} files"


TOOL = {
    "name": "dir_size",
    "description": "Calculate total size of a directory (with safety file limit).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "path": {"type": "STRING", "description": "Directory path"},
            "max_files": {"type": "INTEGER", "description": "Max files to scan"},
        },
    },
    "handler": dir_size,
}
