from __future__ import annotations

import json


def _get_path(obj, path: str):
    cur = obj
    for part in path.split("."):
        if part == "":
            continue
        if isinstance(cur, list):
            try:
                idx = int(part)
            except Exception:
                return None, False
            if idx < 0 or idx >= len(cur):
                return None, False
            cur = cur[idx]
        elif isinstance(cur, dict):
            if part not in cur:
                return None, False
            cur = cur[part]
        else:
            return None, False
    return cur, True


def json_get(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("json") or "").strip()
    path = str(params.get("path") or params.get("key") or "").strip()
    if not text:
        return "Missing JSON text."
    if not path:
        return "Missing path (dot notation, e.g. user.name or items.0.id)."
    try:
        obj = json.loads(text)
        val, ok = _get_path(obj, path)
        if not ok:
            return f"Path not found: {path}"
        if isinstance(val, (dict, list)):
            return json.dumps(val, ensure_ascii=False, indent=2)
        return str(val)
    except Exception as e:
        return f"json_get error: {e}"


TOOL = {
    "name": "json_get",
    "description": "Get a value from JSON using simple dot path (supports list indexes).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "JSON string"},
            "path": {"type": "STRING", "description": "Dot path, e.g. a.b.0.c"},
        },
        "required": ["text", "path"],
    },
    "handler": json_get,
}
