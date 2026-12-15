from __future__ import annotations

from urllib.parse import urlsplit, urlunsplit


def url_strip_query(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    url = str(params.get("url") or "").strip()
    keep_fragment = bool(params.get("keep_fragment", False))
    if not url:
        return "Missing url."
    try:
        p = urlsplit(url)
        frag = p.fragment if keep_fragment else ""
        return urlunsplit((p.scheme, p.netloc, p.path, "", frag))
    except Exception as e:
        return f"url_strip_query error: {e}"


TOOL = {
    "name": "url_strip_query",
    "description": "Remove query string from a URL (optionally keep fragment).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "url": {"type": "STRING", "description": "URL"},
            "keep_fragment": {"type": "BOOLEAN"},
        },
        "required": ["url"],
    },
    "handler": url_strip_query,
}
