"""
Bob Text Toolkit plugin.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_text_toolkit",
    "description": "Quick overview of Bob's text/data tools.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return (
        "BOB // ECHO-7 TEXT TOOLKIT\n"
        "- text_tools, line_tools, line_grep, text_between, text_truncate, text_repeat\n"
        "- regex_tools, extract_emails, extract_urls, text_contains\n"
        "- json_tool, json_get, json_keys, json_flatten, json_merge, json_sort_keys\n"
        "- base64/base32/binary/encoding/hash/jwt tools"
    )
