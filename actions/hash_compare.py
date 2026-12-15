from __future__ import annotations

import hashlib


def _digest(text: str, algo: str) -> str:
    h = hashlib.new(algo)
    h.update(text.encode("utf-8"))
    return h.hexdigest()


def hash_compare(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    a = str(params.get("a") or params.get("text1") or "")
    b = str(params.get("b") or params.get("text2") or "")
    algo = str(params.get("algorithm") or "sha256").lower()
    if algo not in {"md5","sha1","sha256","sha512"}:
        return "Unsupported algorithm."
    ha = _digest(a, algo)
    hb = _digest(b, algo)
    return f"{algo} match: {ha == hb}\nA: {ha}\nB: {hb}"


TOOL = {
    "name": "hash_compare",
    "description": "Compare hashes of two texts (reports match + digests).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "a": {"type": "STRING", "description": "First text"},
            "b": {"type": "STRING", "description": "Second text"},
            "algorithm": {"type": "STRING", "description": "md5|sha1|sha256|sha512"},
        },
        "required": ["a", "b"],
    },
    "handler": hash_compare,
}
