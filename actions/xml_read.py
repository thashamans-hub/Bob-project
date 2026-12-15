from __future__ import annotations

from pathlib import Path
import json
import xml.etree.ElementTree as ET


def _elem_to_dict(elem):
    d = {"tag": elem.tag}
    if elem.attrib:
        d["attributes"] = dict(elem.attrib)
    text = (elem.text or "").strip()
    if text:
        d["text"] = text
    children = [_elem_to_dict(c) for c in list(elem)]
    if children:
        d["children"] = children
    return d


def xml_read(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    path = str(params.get("path") or "").strip()
    if not path:
        return "Missing path."
    p = Path(path).expanduser().resolve()
    if not p.exists() or not p.is_file():
        return f"File not found: {p}"
    try:
        root = ET.parse(p).getroot()
        return json.dumps(_elem_to_dict(root), ensure_ascii=False, indent=2)[:8000]
    except Exception as e:
        return f"xml_read error: {e}"


TOOL = {
    "name": "xml_read",
    "description": "Read an XML file into a simplified JSON structure (read-only).",
    "parameters": {
        "type": "OBJECT",
        "properties": {"path": {"type": "STRING", "description": "Path to XML file"}},
        "required": ["path"],
    },
    "handler": xml_read,
}
