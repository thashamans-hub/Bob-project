"""
Bob JSON Tools plugin.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_json_tools",
    "description": "Quick guide to Bob's JSON actions.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return """BOB // ECHO-7 JSON TOOLS
- Inspect: json_validate, json_count, json_keys, json_path_get
- Transform: json_pretty, json_minify, json_pick, json_remove_keys, json_remove_nulls, json_merge_patch, json_to_kv
- Tip: validate before transforming; use json_path_get for nested values."""
