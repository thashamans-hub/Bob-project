from __future__ import annotations

import zipfile
from pathlib import Path


def zip_tools(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "list").strip().lower()
    path = str(params.get("path") or params.get("file") or "").strip()
    limit = int(params.get("limit") or 30)
    limit = max(1, min(limit, 200))

    if not path:
        return "Missing zip path."
    p = Path(path).expanduser().resolve()
    if not p.exists() or not p.is_file():
        return f"File not found: {p}"
    if p.suffix.lower() != ".zip":
        return "Only .zip files are supported."

    try:
        with zipfile.ZipFile(p, "r") as z:
            if action in {"list", "ls"}:
                names = z.namelist()[:limit]
                return "ZIP contents:\n" + "\n".join(names) if names else "ZIP is empty."
            if action in {"info", "count"}:
                infos = z.infolist()
                total = sum(i.file_size for i in infos)
                comp = sum(i.compress_size for i in infos)
                return f"Files: {len(infos)}, uncompressed: {total} bytes, compressed: {comp} bytes"
            return "Unknown action. Use: list, info."
    except Exception as e:
        return f"Zip error: {e}"


TOOL = {
    "name": "zip_tools",
    "description": "Inspect zip files (read-only): list contents or show size/count info.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "list|info"},
            "path": {"type": "STRING", "description": "Path to .zip file"},
            "limit": {"type": "INTEGER", "description": "Max entries for list (default 30)"},
        },
        "required": ["action", "path"],
    },
    "handler": zip_tools,
}
