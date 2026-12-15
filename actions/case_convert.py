from __future__ import annotations

import re


def _words(text: str):
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
    parts = re.split(r"[^A-Za-z0-9]+", text)
    return [p for p in parts if p]


def case_convert(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("value") or "")
    mode = str(params.get("mode") or params.get("case") or "snake").strip().lower()
    words = _words(text)
    if not words:
        return ""
    try:
        if mode == "snake":
            return "_".join(w.lower() for w in words)
        if mode == "kebab":
            return "-".join(w.lower() for w in words)
        if mode == "camel":
            return words[0].lower() + "".join(w.capitalize() for w in words[1:])
        if mode == "pascal":
            return "".join(w.capitalize() for w in words)
        if mode == "title":
            return " ".join(w.capitalize() for w in words)
        if mode == "upper":
            return "_".join(w.upper() for w in words)
        if mode == "lower":
            return " ".join(w.lower() for w in words)
        return "Unknown mode. Use: snake,kebab,camel,pascal,title,upper,lower."
    except Exception as e:
        return f"case_convert error: {e}"


TOOL = {
    "name": "case_convert",
    "description": "Convert text between naming cases: snake,kebab,camel,pascal,title,upper,lower.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Input text"},
            "mode": {"type": "STRING", "description": "Target case mode"},
        },
        "required": ["text", "mode"],
    },
    "handler": case_convert,
}
