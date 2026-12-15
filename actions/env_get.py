from __future__ import annotations

import os


def env_get(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    name = str(params.get("name") or params.get("key") or "").strip()
    default = params.get("default")
    if not name:
        return "Missing name."
    val = os.environ.get(name)
    if val is None:
        return str(default) if default is not None else "(not set)"
    # Avoid dumping huge values
    return val if len(val) <= 4000 else val[:4000] + "\n...[truncated]"


TOOL = {
    "name": "env_get",
    "description": "Read an environment variable (non-secret-safe use; value returned).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "name": {"type": "STRING", "description": "Environment variable name"},
            "default": {"type": "STRING", "description": "Default if missing"},
        },
        "required": ["name"],
    },
    "handler": env_get,
}
