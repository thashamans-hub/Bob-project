from __future__ import annotations

import json


def _merge(a, b):
    if isinstance(a, dict) and isinstance(b, dict):
        out = dict(a)
        for k, v in b.items():
            if v is None:
                out.pop(k, None)
            else:
                out[k] = _merge(out.get(k), v)
        return out
    return b


def json_merge_patch(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    a = str(params.get("base") or params.get("a") or "").strip()
    b = str(params.get("patch") or params.get("b") or "").strip()
    if not a or not b:
        return "Missing base/patch JSON."
    try:
        ja = json.loads(a)
        jb = json.loads(b)
        return json.dumps(_merge(ja, jb), ensure_ascii=False, indent=2)
    except Exception as e:
        return f"json_merge_patch error: {e}"


TOOL = {
    "name": "json_merge_patch",
    "description": "Apply a simple JSON merge patch (null removes keys in objects).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "base": {"type": "STRING", "description": "Base JSON"},
            "patch": {"type": "STRING", "description": "Patch JSON"},
        },
        "required": ["base", "patch"],
    },
    "handler": json_merge_patch,
}
