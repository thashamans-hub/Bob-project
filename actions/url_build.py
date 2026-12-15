from __future__ import annotations

from urllib.parse import urlencode, urlsplit, urlunsplit, parse_qsl


def url_build(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    base = str(params.get("base") or params.get("url") or "").strip()
    query = params.get("query") or params.get("params") or {}
    if not base:
        return "Missing base URL."
    if isinstance(query, str):
        # allow "a=1&b=2"
        try:
            query = dict(parse_qsl(query, keep_blank_values=True))
        except Exception:
            return "Invalid query string."
    if not isinstance(query, dict):
        return "query/params must be an object or query string."
    try:
        parts = urlsplit(base)
        existing = dict(parse_qsl(parts.query, keep_blank_values=True))
        existing.update({str(k): str(v) for k, v in query.items()})
        new_q = urlencode(existing)
        return urlunsplit((parts.scheme, parts.netloc, parts.path, new_q, parts.fragment))
    except Exception as e:
        return f"url_build error: {e}"


TOOL = {
    "name": "url_build",
    "description": "Build/update URL with query parameters.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "base": {"type": "STRING", "description": "Base URL"},
            "query": {"type": "OBJECT", "description": "Query params object"},
        },
        "required": ["base", "query"],
    },
    "handler": url_build,
}
