from __future__ import annotations

import json


def json_keys(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("json") or "").strip()
    path = str(params.get("path") or "").strip()
    if not text:
        return "Missing JSON text."
    try:
        obj = json.loads(text)
        cur = obj
        if path:
            for part in path.split("."):
                if part == "":
                    continue
                if isinstance(cur, dict):
                    cur = cur.get(part)
                elif isinstance(cur, list) and part.isdigit():
                    i = int(part); cur = cur[i] if 0 <= i < len(cur) else None
                else:
                    cur = None
                if cur is None:
                    break
        if isinstance(cur, dict):
            return "\n".join(map(str, cur.keys()))
        if isinstance(cur, list):
            return f"List length: {len(cur)}"
        return "Target is not an object/list."
    except Exception as e:
        return f"json_keys error: {e}"


TOOL = {
    "name": "json_keys",
    "description": "List keys of a JSON object (optionally at dot path).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "JSON string"},
            "path": {"type": "STRING", "description": "Optional dot path"},
        },
        "required": ["text"],
    },
    "handler": json_keys,
}
