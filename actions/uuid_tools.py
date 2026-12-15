from __future__ import annotations

import uuid


def uuid_tools(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "new").strip().lower()
    value = str(params.get("value") or params.get("uuid") or "").strip()
    try:
        if action in {"new", "v4", "generate"}:
            return str(uuid.uuid4())
        if action == "validate":
            if not value:
                return "Missing uuid value."
            u = uuid.UUID(value)
            return f"Valid UUID: {u} (version {u.version})"
        return "Unknown action. Use: new, validate."
    except Exception as e:
        return f"uuid_tools error: {e}"


TOOL = {
    "name": "uuid_tools",
    "description": "Generate UUIDv4 or validate a UUID string.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "new|validate"},
            "value": {"type": "STRING", "description": "UUID for validate"},
        },
        "required": ["action"],
    },
    "handler": uuid_tools,
}
