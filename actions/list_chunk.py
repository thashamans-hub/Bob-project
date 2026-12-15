from __future__ import annotations

import json


def list_chunk(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "").strip()
    size = int(params.get("size") or params.get("chunk_size") or 0)
    if not text:
        return "Missing text."
    if size <= 0:
        return "Missing/invalid size."
    # try JSON array, fallback to lines
    items = None
    try:
        obj = json.loads(text)
        if isinstance(obj, list):
            items = obj
    except Exception:
        pass
    if items is None:
        items = [l for l in text.splitlines() if l.strip()]
    chunks = [items[i:i+size] for i in range(0, len(items), size)]
    return json.dumps(chunks, ensure_ascii=False, indent=2)


TOOL = {
    "name": "list_chunk",
    "description": "Chunk a JSON array or newline list into groups of size N.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "JSON array or newline-separated items"},
            "size": {"type": "INTEGER", "description": "Chunk size"},
        },
        "required": ["text", "size"],
    },
    "handler": list_chunk,
}
