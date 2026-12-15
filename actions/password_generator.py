from __future__ import annotations

import secrets
import string
import uuid


def password_generator(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "password").strip().lower()
    length = int(params.get("length") or 16)
    length = max(6, min(length, 128))
    symbols = bool(params.get("symbols", True))

    if action in {"uuid", "guid"}:
        return str(uuid.uuid4())

    if action in {"token", "hex"}:
        n = max(8, min(int(params.get("bytes") or 32), 128))
        return secrets.token_hex(n)

    if action in {"password", "pass", "pw"}:
        alphabet = string.ascii_letters + string.digits
        if symbols:
            alphabet += "!@#$%^&*()-_=+[]{}"
        pwd = "".join(secrets.choice(alphabet) for _ in range(length))
        return pwd

    return "Unknown action. Use: password, uuid, token."


TOOL = {
    "name": "password_generator",
    "description": "Generate secure passwords, UUIDs, or hex tokens.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "password | uuid | token"},
            "length": {"type": "INTEGER", "description": "Password length (default 16)"},
            "symbols": {"type": "BOOLEAN", "description": "Include symbols in password (default true)"},
            "bytes": {"type": "INTEGER", "description": "Bytes for token/hex (default 32)"},
        },
        "required": ["action"],
    },
    "handler": password_generator,
}
