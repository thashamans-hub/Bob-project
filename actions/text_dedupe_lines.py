from __future__ import annotations


def text_dedupe_lines(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    keep_empty = bool(params.get("keep_empty", False))
    case_sensitive = bool(params.get("case_sensitive", True))
    if not text:
        return "Missing text."
    seen = set()
    out = []
    for line in text.splitlines():
        if not line.strip() and not keep_empty:
            continue
        key = line if case_sensitive else line.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(line)
    return "\n".join(out) if out else "(no lines)"


TOOL = {
    "name": "text_dedupe_lines",
    "description": "Remove duplicate lines from text.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Input text"},
            "keep_empty": {"type": "BOOLEAN"},
            "case_sensitive": {"type": "BOOLEAN"},
        },
        "required": ["text"],
    },
    "handler": text_dedupe_lines,
}
