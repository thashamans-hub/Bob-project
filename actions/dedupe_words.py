from __future__ import annotations

import re


def dedupe_words(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    if not text:
        return "Missing text."
    seen = set()
    out = []
    for w in re.split(r"(\s+)", text):
        if w.isspace() or w == "":
            out.append(w)
            continue
        k = w.lower()
        if k in seen:
            continue
        seen.add(k)
        out.append(w)
    return "".join(out)


TOOL = {
    "name": "dedupe_words",
    "description": "Remove duplicate words while preserving spacing/order (case-insensitive).",
    "parameters": {
        "type": "OBJECT",
        "properties": {"text": {"type": "STRING", "description": "Input text"}},
        "required": ["text"],
    },
    "handler": dedupe_words,
}
