from __future__ import annotations

import difflib


def text_diff(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    a = str(params.get("a") or params.get("text1") or params.get("before") or "")
    b = str(params.get("b") or params.get("text2") or params.get("after") or "")
    if a == b:
        return "No differences."
    diff = difflib.unified_diff(
        a.splitlines(), b.splitlines(),
        fromfile="before", tofile="after", lineterm=""
    )
    out = "\n".join(list(diff)[:200])
    return out or "No differences."


TOOL = {
    "name": "text_diff",
    "description": "Show a unified diff between two texts (limited output).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "a": {"type": "STRING", "description": "Before/text1"},
            "b": {"type": "STRING", "description": "After/text2"},
        },
        "required": ["a", "b"],
    },
    "handler": text_diff,
}
