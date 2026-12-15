from __future__ import annotations

_CODES = {
    200: "OK", 201: "Created", 204: "No Content", 301: "Moved Permanently", 302: "Found",
    304: "Not Modified", 400: "Bad Request", 401: "Unauthorized", 403: "Forbidden", 404: "Not Found",
    405: "Method Not Allowed", 408: "Request Timeout", 409: "Conflict", 429: "Too Many Requests",
    500: "Internal Server Error", 502: "Bad Gateway", 503: "Service Unavailable", 504: "Gateway Timeout",
}


def http_status_codes(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    code = params.get("code")
    if code is None:
        return "\n".join(f"{k}: {v}" for k, v in _CODES.items())
    try:
        c = int(code)
    except Exception:
        return "Invalid code."
    name = _CODES.get(c)
    return f"{c} {name}" if name else f"{c}: unknown/common code not in short list."


TOOL = {
    "name": "http_status_codes",
    "description": "Lookup common HTTP status codes or list a short reference.",
    "parameters": {
        "type": "OBJECT",
        "properties": {"code": {"type": "INTEGER", "description": "HTTP status code"}},
    },
    "handler": http_status_codes,
}
