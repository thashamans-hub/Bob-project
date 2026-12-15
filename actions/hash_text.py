from __future__ import annotations

import hashlib


def hash_text(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("value") or "")
    algo = str(params.get("algorithm") or params.get("algo") or "sha256").strip().lower()
    if not text:
        return "Missing text."
    allowed = {"md5", "sha1", "sha256", "sha512"}
    if algo not in allowed:
        return f"Unsupported algorithm. Use: {', '.join(sorted(allowed))}."
    try:
        h = hashlib.new(algo)
        h.update(text.encode("utf-8"))
        return f"{algo}: {h.hexdigest()}"
    except Exception as e:
        return f"hash_text error: {e}"


TOOL = {
    "name": "hash_text",
    "description": "Hash text using md5/sha1/sha256/sha512.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Text to hash"},
            "algorithm": {"type": "STRING", "description": "md5|sha1|sha256|sha512"},
        },
        "required": ["text"],
    },
    "handler": hash_text,
}
