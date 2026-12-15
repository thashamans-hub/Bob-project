from __future__ import annotations


def text_split(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    sep = str(params.get("separator") or params.get("sep") or ",")
    limit = int(params.get("limit") or 0)
    if not text:
        return "Missing text."
    parts = text.split(sep) if limit <= 0 else text.split(sep, limit)
    parts = [p.strip() for p in parts if p.strip()]
    return "\n".join(parts) if parts else "(no parts)"


TOOL = {
    "name": "text_split",
    "description": "Split text by separator and return trimmed parts.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Input text"},
            "separator": {"type": "STRING", "description": "Separator (default comma)"},
            "limit": {"type": "INTEGER", "description": "Max splits (0=all)"},
        },
        "required": ["text"],
    },
    "handler": text_split,
}
