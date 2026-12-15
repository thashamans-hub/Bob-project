from __future__ import annotations

import json


def _get_path(obj, path: str):
    cur = obj
    for part in [p for p in path.split(".") if p]:
        if isinstance(cur, list):
            try:
                cur = cur[int(part)]
            except Exception:
                return None, False
        elif isinstance(cur, dict):
            if part not in cur:
                return None, False
            cur = cur[part]
        else:
            return None, False
    return cur, True


def json_path_get(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("json") or "").strip()
    path = str(params.get("path") or params.get("key") or "").strip()
    if not text:
        return "Missing JSON text."
    if not path:
        return "Missing path."
    try:
        obj = json.loads(text)
    except Exception as e:
        return f"json_path_get parse error: {e}"
    val, ok = _get_path(obj, path)
    if not ok:
        return "(not found)"
    if isinstance(val, (dict, list)):
        return json.dumps(val, ensure_ascii=False, indent=2)
    return str(val)


TOOL = {
    "name": "json_path_get",
    "description": "Get a value from JSON using a simple dot path (supports list indexes).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "JSON text"},
            "path": {"type": "STRING", "description": "Dot path, e.g. a.b.0.c"},
        },
        "required": ["text", "path"],
    },
    "handler": json_path_get,
}
