from __future__ import annotations

import csv
import io
import json


def json_to_csv(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("json") or "").strip()
    if not text:
        return "Missing JSON text."
    try:
        obj = json.loads(text)
        if isinstance(obj, dict):
            obj = [obj]
        if not isinstance(obj, list) or not obj:
            return "JSON must be an object or array of objects."
        rows = [r for r in obj if isinstance(r, dict)]
        if not rows:
            return "No object rows found."
        # collect headers
        headers = []
        seen = set()
        for r in rows:
            for k in r.keys():
                if k not in seen:
                    seen.add(k); headers.append(k)
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=headers, extrasaction="ignore")
        w.writeheader()
        for r in rows[:500]:
            w.writerow({k: r.get(k, "") for k in headers})
        return buf.getvalue()
    except Exception as e:
        return f"json_to_csv error: {e}"


TOOL = {
    "name": "json_to_csv",
    "description": "Convert JSON array/object to CSV (limited rows).",
    "parameters": {
        "type": "OBJECT",
        "properties": {"text": {"type": "STRING", "description": "JSON array of objects"}},
        "required": ["text"],
    },
    "handler": json_to_csv,
}
