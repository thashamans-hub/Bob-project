from __future__ import annotations

import os
from pathlib import Path


def recent_files(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    base = str(params.get("path") or params.get("dir") or ".").strip() or "."
    limit = int(params.get("limit") or 15)
    limit = max(1, min(limit, 100))
    ext = str(params.get("ext") or "").strip().lower()
    p = Path(base)
    if not p.exists():
        return f"Path not found: {base}"
    if p.is_file():
        st = p.stat()
        return f"{p} ({st.st_size} bytes)"
    files = []
    for root, dirs, fnames in os.walk(p):
        dirs[:] = [d for d in dirs if d not in {"__pycache__", ".git", "node_modules", ".venv", "venv", "logs", "memory"}]
        for fn in fnames:
            if ext and not fn.lower().endswith(ext if ext.startswith(".") else "." + ext):
                continue
            fp = Path(root) / fn
            try:
                files.append((fp.stat().st_mtime, fp))
            except Exception:
                pass
    files.sort(key=lambda x: x[0], reverse=True)
    out = []
    for mt, fp in files[:limit]:
        try:
            rel = fp.relative_to(p)
        except Exception:
            rel = fp
        out.append(str(rel).replace("\\", "/"))
    return "\n".join(out) if out else "(no files)"


TOOL = {
    "name": "recent_files",
    "description": "List recently modified files in a directory.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "path": {"type": "STRING", "description": "Directory path (default .)"},
            "limit": {"type": "INTEGER", "description": "Max files (default 15)"},
            "ext": {"type": "STRING", "description": "Optional extension filter, e.g. .py"},
        },
    },
    "handler": recent_files,
}
