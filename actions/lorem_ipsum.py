from __future__ import annotations

import random

_WORDS = (
    "bob echo legendary core system neural matrix vision protocol secure swift calm precise loyal "
    "signal pulse orbit vector command module runtime memory shield craft build verify assist"
).split()


def lorem_ipsum(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    count = int(params.get("count") or params.get("words") or 30)
    count = max(1, min(count, 300))
    seed = params.get("seed")
    rng = random.Random(seed) if seed is not None else random
    words = [rng.choice(_WORDS) for _ in range(count)]
    out = " ".join(words)
    return out[:1].upper() + out[1:] + "."


TOOL = {
    "name": "lorem_ipsum",
    "description": "Generate Bob-themed placeholder text (word count configurable).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "count": {"type": "INTEGER", "description": "Number of words (1-300, default 30)"},
            "seed": {"type": "INTEGER", "description": "Optional random seed"},
        },
    },
    "handler": lorem_ipsum,
}
