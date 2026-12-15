from __future__ import annotations


def _to_list(v):
    if isinstance(v, list):
        return [str(x).strip() for x in v]
    if isinstance(v, str):
        if "\n" in v:
            return [x.strip() for x in v.splitlines()]
        return [x.strip() for x in v.split(",")]
    return []


def list_unique(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    items = _to_list(params.get("items") or params.get("text") or [])
    keep_empty = bool(params.get("keep_empty", False))
    case_sensitive = bool(params.get("case_sensitive", False))
    seen = set()
    out = []
    for item in items:
        if not item and not keep_empty:
            continue
        key = item if case_sensitive else item.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(item)
    return "\n".join(out) if out else "(empty)"


TOOL = {
    "name": "list_unique",
    "description": "Remove duplicate items from a list/comma/newline text.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "items": {"type": "STRING", "description": "Comma/newline-separated items"},
            "keep_empty": {"type": "BOOLEAN"},
            "case_sensitive": {"type": "BOOLEAN"},
        },
        "required": ["items"],
    },
    "handler": list_unique,
}
