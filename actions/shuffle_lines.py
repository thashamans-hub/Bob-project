from __future__ import annotations

import random


def shuffle_lines(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    seed = params.get("seed")
    if not text:
        return "Missing text."
    lines = text.splitlines()
    rng = random.Random(seed) if seed is not None else random.Random()
    rng.shuffle(lines)
    return "\n".join(lines)


TOOL = {
    "name": "shuffle_lines",
    "description": "Shuffle lines of text (optional seed).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Input text"},
            "seed": {"type": "INTEGER", "description": "Optional seed"},
        },
        "required": ["text"],
    },
    "handler": shuffle_lines,
}
