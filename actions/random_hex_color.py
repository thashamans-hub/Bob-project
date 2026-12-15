from __future__ import annotations

import random


def random_hex_color(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    count = int(params.get("count") or 1)
    count = max(1, min(count, 20))
    seed = params.get("seed")
    rng = random.Random(seed) if seed is not None else random
    colors = ["#%06x" % rng.randint(0, 0xFFFFFF) for _ in range(count)]
    return "\n".join(colors)


TOOL = {
    "name": "random_hex_color",
    "description": "Generate random hex color(s).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "count": {"type": "INTEGER", "description": "Number of colors (1-20)"},
            "seed": {"type": "INTEGER", "description": "Optional seed"},
        },
    },
    "handler": random_hex_color,
}
