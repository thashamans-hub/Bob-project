from __future__ import annotations

import hashlib
from pathlib import Path


def hash_file(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    path = str(params.get("path") or params.get("file") or "").strip()
    algo = str(params.get("algorithm") or params.get("algo") or "sha256").strip().lower()

    if not path:
        return "Missing path."
    p = Path(path).expanduser()
    if not p.exists() or not p.is_file():
        return f"File not found: {p}"

    if algo not in {"md5", "sha1", "sha256", "sha512"}:
        return "Unsupported algorithm. Use md5, sha1, sha256, sha512."

    try:
        h = hashlib.new(algo)
        with p.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        return f"{algo} {p.name}: {h.hexdigest()}"
    except Exception as e:
        return f"Hash failed: {e}"


TOOL = {
    "name": "hash_file",
    "description": "Compute file hash/checksum (md5, sha1, sha256, sha512).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "path": {"type": "STRING", "description": "Path to file"},
            "algorithm": {"type": "STRING", "description": "md5|sha1|sha256|sha512 (default sha256)"},
        },
        "required": ["path"],
    },
    "handler": hash_file,
}
