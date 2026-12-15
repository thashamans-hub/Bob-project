from __future__ import annotations

import ipaddress


def ip_validate(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    value = str(params.get("ip") or params.get("value") or "").strip()
    if not value:
        return "Missing ip/value."
    try:
        ip = ipaddress.ip_address(value)
        kind = "IPv6" if ip.version == 6 else "IPv4"
        flags = []
        if ip.is_private: flags.append("private")
        if ip.is_loopback: flags.append("loopback")
        if ip.is_global: flags.append("global")
        if ip.is_multicast: flags.append("multicast")
        return f"Valid {kind}: {ip} ({', '.join(flags) if flags else 'no special flags'})"
    except Exception as e:
        return f"Invalid IP: {e}"


TOOL = {
    "name": "ip_validate",
    "description": "Validate an IPv4/IPv6 address and report basic flags.",
    "parameters": {
        "type": "OBJECT",
        "properties": {"ip": {"type": "STRING", "description": "IP address"}},
        "required": ["ip"],
    },
    "handler": ip_validate,
}
