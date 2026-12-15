from __future__ import annotations

from urllib.parse import urlparse, urlencode, parse_qs, quote, unquote, urlunparse


def url_tools(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "parse").strip().lower()
    url = str(params.get("url") or "").strip()
    text = str(params.get("text") or "").strip()

    if action in {"encode", "quote"}:
        return quote(text or url, safe="")
    if action in {"decode", "unquote"}:
        return unquote(text or url)

    if not url:
        return "Missing url."

    if action in {"parse"}:
        p = urlparse(url)
        return (
            f"scheme={p.scheme}\nnetloc={p.netloc}\npath={p.path}\n"
            f"params={p.params}\nquery={p.query}\nfragment={p.fragment}"
        )

    if action in {"query_params", "params"}:
        p = urlparse(url)
        qs = parse_qs(p.query, keep_blank_values=True)
        if not qs:
            return "(no query params)"
        return "\n".join(f"{k}={','.join(v)}" for k, v in qs.items())

    if action in {"add_query"}:
        extra = params.get("query") if isinstance(params.get("query"), dict) else {}
        if not extra:
            return "Missing query object."
        p = urlparse(url)
        qs = parse_qs(p.query, keep_blank_values=True)
        for k, v in extra.items():
            qs[str(k)] = [str(v)]
        new_q = urlencode(qs, doseq=True)
        return urlunparse(p._replace(query=new_q))

    return "Unknown action. Use: parse, query_params, add_query, encode, decode."


TOOL = {
    "name": "url_tools",
    "description": "URL utilities: parse, query params, add query, URL encode/decode.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "parse|query_params|add_query|encode|decode"},
            "url": {"type": "STRING", "description": "URL to process"},
            "text": {"type": "STRING", "description": "Text for encode/decode"},
            "query": {"type": "OBJECT", "description": "Query params to add (for add_query)", "properties": {}},
        },
        "required": ["action"],
    },
    "handler": url_tools,
}
