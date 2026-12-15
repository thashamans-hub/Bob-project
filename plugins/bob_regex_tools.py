"""
Bob Regex Tools plugin.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_regex_tools",
    "description": "Quick guide to Bob's regex/text extraction actions.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return """BOB // ECHO-7 REGEX TOOLS
- Extract: extract_numbers, extract_emails, extract_urls, regex_extract (where available)
- Filter: lines_filter, text_contains_any
- Transform: text_clean, text_split, text_dedupe_lines
- Tip: test patterns on small samples; prefer explicit anchors for precision."""
