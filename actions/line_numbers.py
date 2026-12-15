from __future__ import annotations


def line_numbers(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    start = int(params.get("start") or 1)
    sep = str(params.get("separator") or ": ")
    if text == "":
        return "Missing text."
    lines = text.splitlines()
    width = len(str(start + len(lines) - 1))
    return "\n".join(f"{i:>{width}}{sep}{line}" for i, line in enumerate(lines, start=start))


TOOL = {
    "name": "line_numbers",
    "description": "Add line numbers to text.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Input text"},
            "start": {"type": "INTEGER", "description": "Starting line number"},
            "separator": {"type": "STRING", "description": "Separator after number"},
        },
        "required": ["text"],
    },
    "handler": line_numbers,
}
