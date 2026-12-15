from __future__ import annotations

import base64
import json


def _b64url_decode(s: str) -> bytes:
    s = str(s or "").strip()
    pad = "=" * (-len(s) % 4)
    return base64.urlsafe_b64decode(s + pad)


def jwt_tools(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "decode").strip().lower()
    token = str(params.get("token") or params.get("jwt") or "").strip()
    if not token:
        return "Missing token."
    try:
        parts = token.split(".")
        if len(parts) < 2:
            return "Invalid JWT format."
        header = json.loads(_b64url_decode(parts[0]).decode("utf-8", errors="replace"))
        payload = json.loads(_b64url_decode(parts[1]).decode("utf-8", errors="replace"))
        if action in {"decode", "payload"}:
            return json.dumps({"header": header, "payload": payload}, ensure_ascii=False, indent=2)
        if action == "header":
            return json.dumps(header, ensure_ascii=False, indent=2)
        return "Unknown action. Use: decode, header, payload."
    except Exception as e:
        return f"JWT decode failed (no signature verification performed): {e}"


TOOL = {
    "name": "jwt_tools",
    "description": "Decode JWT header/payload for inspection (NO signature verification).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "decode|header|payload"},
            "token": {"type": "STRING", "description": "JWT token"},
        },
        "required": ["token"],
    },
    "handler": jwt_tools,
}
