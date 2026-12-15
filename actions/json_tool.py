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
                return None, f"Invalid list index '{part}'"
            if idx < 0 or idx >= len(cur):
                return None, f"Index out of range '{part}'"
            cur = cur[idx]
        elif isinstance(cur, dict):
            if part not in cur:
                return None, f"Key not found '{part}'"
            cur = cur[part]
        else:
            return None, f"Cannot traverse into {type(cur).__name__}"
    return cur, None


def json_tool(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "pretty").strip().lower()
    text = str(params.get("text") or params.get("json") or "").strip()
    path = str(params.get("path") or "").strip()

    if not text:
        return "Missing JSON text."

    try:
        obj = json.loads(text)
    except Exception as e:
        return f"Invalid JSON: {e}"

    if action in {"pretty", "format"}:
        return json.dumps(obj, ensure_ascii=False, indent=2)
    if action in {"minify", "compact"}:
        return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    if action in {"validate"}:
        return "Valid JSON."
    if action in {"keys"}:
        if isinstance(obj, dict):
            return "\n".join(map(str, obj.keys()))
        return "JSON root is not an object."
    if action in {"get", "path"}:
        if not path:
            return "Missing path for get."
        val, err = _get_path(obj, path)
        if err:
            return err
        if isinstance(val, (dict, list)):
            return json.dumps(val, ensure_ascii=False, indent=2)
        return str(val)

    return "Unknown action. Use: pretty, minify, validate, keys, get."


TOOL = {
    "name": "json_tool",
    "description": "JSON utilities: pretty/minify, validate, list keys, get value by dot path.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "pretty|minify|validate|keys|get"},
            "text": {"type": "STRING", "description": "JSON string"},
            "path": {"type": "STRING", "description": "Dot path for get, e.g. a.b.0.name"},
        },
        "required": ["action", "text"],
    },
    "handler": json_tool,
}
