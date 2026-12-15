from __future__ import annotations

import hashlib
from pathlib import Path


def file_hash_sha256(parameters: dict | None = None, **kwargs) -> str:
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
        h = hashlib.sha256()
        with p.open("rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()
    except Exception as e:
        return f"file_hash_sha256 error: {e}"


TOOL = {
    "name": "file_hash_sha256",
    "description": "Compute SHA-256 hash of a file.",
    "parameters": {"type": "OBJECT", "properties": {"path": {"type": "STRING"}}, "required": ["path"]},
    "handler": file_hash_sha256,
}
