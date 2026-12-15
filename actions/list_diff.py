from __future__ import annotations


def _to_list(v):
    if isinstance(v, list):
        return [str(x) for x in v]
    if isinstance(v, str):
        if "\n" in v:
            return [x.strip() for x in v.splitlines() if x.strip()]
        return [x.strip() for x in v.split(",") if x.strip()]
    return []


def list_diff(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    a = _to_list(params.get("a") or params.get("list1") or [])
    b = _to_list(params.get("b") or params.get("list2") or [])
    sa, sb = set(a), set(b)
    only_a = sorted(sa - sb)
    only_b = sorted(sb - sa)
    both = sorted(sa & sb)
    return (
        f"only_a({len(only_a)}): {', '.join(only_a[:50])}\n"
        f"only_b({len(only_b)}): {', '.join(only_b[:50])}\n"
        f"both({len(both)}): {', '.join(both[:50])}"
    )


TOOL = {
    "name": "list_diff",
    "description": "Compare two lists/CSV/newline strings and show differences.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "a": {"type": "STRING", "description": "List 1 (comma/newline)"},
            "b": {"type": "STRING", "description": "List 2 (comma/newline)"},
        },
        "required": ["a", "b"],
    },
    "handler": list_diff,
}
