from __future__ import annotations

import secrets
import string


def random_id(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    length = int(params.get("length") or 12)
    length = max(4, min(length, 128))
    alphabet = str(params.get("alphabet") or "alnum").lower()
    if alphabet == "hex":
        chars = "0123456789abcdef"
    elif alphabet == "alpha":
        chars = string.ascii_letters
    elif alphabet == "numeric":
        chars = string.digits
    else:
        chars = string.ascii_letters + string.digits
    return "".join(secrets.choice(chars) for _ in range(length))


TOOL = {
    "name": "random_id",
    "description": "Generate a random ID/token.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "length": {"type": "INTEGER", "description": "Length (4-128, default 12)"},
            "alphabet": {"type": "STRING", "description": "alnum|hex|alpha|numeric"},
        },
    },
    "handler": random_id,
}
