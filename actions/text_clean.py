from __future__ import annotations

import re


def text_clean(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    mode = str(params.get("mode") or "spaces").strip().lower()
    if not text:
        return "Missing text."
    if mode in {"spaces", "collapse"}:
        return re.sub(r"[ \t]+", " ", text).strip()
    if mode in {"empty_lines", "remove_empty"}:
        return "\n".join(l for l in text.splitlines() if l.strip())
    if mode in {"trim_lines", "trim"}:
        return "\n".join(l.strip() for l in text.splitlines())
    if mode in {"all"}:
        t = "\n".join(l.strip() for l in text.splitlines() if l.strip())
        return re.sub(r"[ \t]+", " ", t).strip()
    return "Unknown mode. Use: spaces, empty_lines, trim_lines, all."


TOOL = {
    "name": "text_clean",
    "description": "Clean text: collapse spaces, remove empty lines, trim lines, or all.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Input text"},
            "mode": {"type": "STRING", "description": "spaces|empty_lines|trim_lines|all"},
        },
        "required": ["text"],
    },
    "handler": text_clean,
}
