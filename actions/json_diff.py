from __future__ import annotations

import json


def json_diff(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    a = str(params.get("a") or params.get("before") or "").strip()
    b = str(params.get("b") or params.get("after") or "").strip()
    if not a or not b:
        return "Missing a/b JSON."
    try:
        ja = json.loads(a)
        jb = json.loads(b)
    except Exception as e:
        return f"json_diff parse error: {e}"
    changes = []

    def walk(x, y, path="$"):
        if type(x) != type(y):
            changes.append(f"{path}: type {type(x).__name__} -> {type(y).__name__}")
            return
        if isinstance(x, dict):
            keys = sorted(set(x.keys()) | set(y.keys()))
            for k in keys:
                p = f"{path}.{k}"
                if k not in x:
                    changes.append(f"{p}: added")
                elif k not in y:
                    changes.append(f"{p}: removed")
                else:
                    walk(x[k], y[k], p)
        elif isinstance(x, list):
            if x == y:
                return
            if len(x) != len(y):
                changes.append(f"{path}: list length {len(x)} -> {len(y)}")
            for i, (vx, vy) in enumerate(zip(x, y)):
                walk(vx, vy, f"{path}[{i}]")
        else:
            if x != y:
                changes.append(f"{path}: {x!r} -> {y!r}")

    walk(ja, jb)
    return "\n".join(changes[:200]) if changes else "No differences." 


TOOL = {
    "name": "json_diff",
    "description": "Compare two JSON values and list structural/value changes (limited).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "a": {"type": "STRING", "description": "Before JSON"},
            "b": {"type": "STRING", "description": "After JSON"},
        },
        "required": ["a", "b"],
    },
    "handler": json_diff,
}
