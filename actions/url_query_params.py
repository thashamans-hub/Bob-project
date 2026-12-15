from __future__ import annotations

from urllib.parse import parse_qsl, urlparse


def url_query_params(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    url = str(params.get("url") or "").strip()
    if not url:
        return "Missing url."
    try:
        q = parse_qsl(urlparse(url).query, keep_blank_values=True)
        if not q:
            return "(no query params)"
        return "\n".join(f"{k}={v}" for k, v in q)
    except Exception as e:
        return f"url_query_params error: {e}"


TOOL = {
    "name": "url_query_params",
    "description": "Extract query parameters from a URL.",
    "parameters": {
        "type": "OBJECT",
        "properties": {"url": {"type": "STRING", "description": "URL"}},
        "required": ["url"],
    },
    "handler": url_query_params,
}
