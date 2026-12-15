from __future__ import annotations

import secrets
import string


def random_password(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    length = int(params.get("length") or 16)
    length = max(8, min(length, 128))
    use_symbols = bool(params.get("symbols", True))
    chars = string.ascii_letters + string.digits
    if use_symbols:
        chars += "!@#$%^&*_-+=?"
    # ensure at least one of each selected class
    pw = [secrets.choice(string.ascii_lowercase), secrets.choice(string.ascii_uppercase), secrets.choice(string.digits)]
    if use_symbols:
        pw.append(secrets.choice("!@#$%^&*_-+=?"))
    while len(pw) < length:
        pw.append(secrets.choice(chars))
    secrets.SystemRandom().shuffle(pw)
    return "".join(pw[:length])


TOOL = {
    "name": "random_password",
    "description": "Generate a random password.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "length": {"type": "INTEGER", "description": "Length (8-128, default 16)"},
            "symbols": {"type": "BOOLEAN", "description": "Include symbols (default true)"},
        },
    },
    "handler": random_password,
}
