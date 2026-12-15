from __future__ import annotations

import csv
import io


def csv_sort_by_column(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("csv") or "").strip()
    col = params.get("column") or params.get("by") or 0
    reverse = bool(params.get("reverse", False))
    numeric = bool(params.get("numeric", False))
    if not text:
        return "Missing CSV text."
    try:
        rows = list(csv.reader(io.StringIO(text)))
    except Exception as e:
        return f"csv_sort_by_column error: {e}"
    if len(rows) < 2:
        return text
    header, body = rows[0], rows[1:]
    idx = 0
    s = str(col).strip()
    if s.isdigit() or (s.startswith("-") and s[1:].isdigit()):
        idx = int(s)
    else:
        for i, h in enumerate(header):
            if h.strip().lower() == s.lower():
                idx = i
                break
    def key(r):
        v = r[idx] if idx < len(r) else ""
        if numeric:
            try:
                return float(v.replace(",", ".").strip())
            except Exception:
                return float("inf")
        return v.lower()
    body.sort(key=key, reverse=reverse)
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(header)
    w.writerows(body)
    return out.getvalue().rstrip("\n")


TOOL = {
    "name": "csv_sort_by_column",
    "description": "Sort CSV rows by a column name or index (header preserved).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "CSV text"},
            "column": {"type": "STRING", "description": "Column name or 0-based index"},
            "reverse": {"type": "BOOLEAN"},
            "numeric": {"type": "BOOLEAN"},
        },
        "required": ["text"],
    },
    "handler": csv_sort_by_column,
}
