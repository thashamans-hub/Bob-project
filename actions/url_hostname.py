from __future__ import annotations

from urllib.parse import urlparse


def url_hostname(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    url = str(params.get("url") or params.get("text") or "").strip()
    if not url:
        return "Missing url."
    try:
        p = urlparse(url)
        host = p.hostname or ""
        if not host:
            return "No hostname found."
        port = f":{p.port}" if p.port else ""
        return host + port
    except Exception as e:
        return f"url_hostname error: {e}"


TOOL = {
    "name": "url_hostname",
    "description": "Extract hostname (and port) from a URL.",
    "parameters": {
        "type": "OBJECT",
        "properties": {"url": {"type": "STRING", "description": "URL"}},
        "required": ["url"],
    },
    "handler": url_hostname,
}
