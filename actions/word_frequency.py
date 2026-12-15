from __future__ import annotations

import re
from collections import Counter


def word_frequency(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    limit = int(params.get("limit") or 10)
    limit = max(1, min(limit, 100))
    if not text.strip():
        return "Missing text."
    words = re.findall(r"[A-Za-z0-9_åäöÅÄÖ]+", text.lower())
    if not words:
        return "No words found."
    common = Counter(words).most_common(limit)
    return "\n".join(f"{w}: {c}" for w, c in common)


TOOL = {
    "name": "word_frequency",
    "description": "Count top word frequencies in text.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Input text"},
            "limit": {"type": "INTEGER", "description": "Top N (default 10)"},
        },
        "required": ["text"],
    },
    "handler": word_frequency,
}
