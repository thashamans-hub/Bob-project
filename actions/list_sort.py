from __future__ import annotations


def list_sort(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    sep = str(params.get("separator") or "auto")
    reverse = bool(params.get("reverse") or False)
    unique = bool(params.get("unique") or False)
    if not text:
        return "Missing text."
    if sep == "auto":
        items = text.splitlines() if "\n" in text else [x.strip() for x in text.split(",")]
    elif sep == "\\n":
        items = text.splitlines()
    else:
        items = text.split(sep)
    items = [x.strip() for x in items if x.strip() != ""]
    if unique:
        seen = set(); dedup=[]
        for x in items:
            if x not in seen:
                seen.add(x); dedup.append(x)
        items = dedup
    items.sort(reverse=reverse)
    return "\n".join(items)


TOOL = {
    "name": "list_sort",
    "description": "Sort a comma/newline/sep-separated list; optional unique/reverse.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Input list"},
            "separator": {"type": "STRING", "description": "auto|,|\\n|custom"},
            "reverse": {"type": "BOOLEAN"},
            "unique": {"type": "BOOLEAN"},
        },
        "required": ["text"],
    },
    "handler": list_sort,
}
