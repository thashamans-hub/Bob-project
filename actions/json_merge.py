from __future__ import annotations

import json


def _merge(a, b):
    if isinstance(a, dict) and isinstance(b, dict):
        out = dict(a)
        for k, v in b.items():
            if k in out:
                out[k] = _merge(out[k], v)
            else:
                out[k] = v
        return out
    return b


def json_merge(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    a_text = str(params.get("a") or params.get("base") or "").strip()
    b_text = str(params.get("b") or params.get("overlay") or "").strip()
    if not a_text or not b_text:
        return "Missing a/base and b/overlay JSON."
    try:
        a = json.loads(a_text)
        b = json.loads(b_text)
        return json.dumps(_merge(a, b), ensure_ascii=False, indent=2)
    except Exception as e:
        return f"json_merge error: {e}"


TOOL = {
    "name": "json_merge",
    "description": "Deep-merge two JSON objects (overlay wins).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "a": {"type": "STRING", "description": "Base JSON"},
            "b": {"type": "STRING", "description": "Overlay JSON"},
        },
        "required": ["a", "b"],
    },
    "handler": json_merge,
}
