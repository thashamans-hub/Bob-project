from __future__ import annotations


def line_tools(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "trim").strip().lower()
    text = str(params.get("text") or "")
    lines = text.splitlines()
    try:
        if action == "trim":
            out = [l.strip() for l in lines]
        elif action == "dedupe":
            seen = set(); out = []
            for l in lines:
                if l not in seen:
                    seen.add(l); out.append(l)
        elif action == "sort":
            out = sorted(lines)
        elif action == "sort_desc":
            out = sorted(lines, reverse=True)
        elif action == "number":
            out = [f"{i+1}: {l}" for i, l in enumerate(lines)]
        elif action == "reverse":
            out = list(reversed(lines))
        else:
            return "Unknown action. Use: trim,dedupe,sort,sort_desc,number,reverse."
        return "\n".join(out)
    except Exception as e:
        return f"line_tools error: {e}"


TOOL = {
    "name": "line_tools",
    "description": "Line operations: trim, dedupe, sort, sort_desc, number, reverse.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "trim|dedupe|sort|sort_desc|number|reverse"},
            "text": {"type": "STRING", "description": "Input text"},
        },
        "required": ["action", "text"],
    },
    "handler": line_tools,
}
