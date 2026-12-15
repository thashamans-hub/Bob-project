from __future__ import annotations


def text_indent(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    spaces = int(params.get("spaces") or 2)
    spaces = max(0, min(spaces, 16))
    prefix = " " * spaces
    if not text:
        return "Missing text."
    return "\n".join((prefix + l if l else l) for l in text.splitlines())


TOOL = {
    "name": "text_indent",
    "description": "Indent each line of text by N spaces.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Input text"},
            "spaces": {"type": "INTEGER", "description": "Spaces per line (0-16)"},
        },
        "required": ["text"],
    },
    "handler": text_indent,
}
