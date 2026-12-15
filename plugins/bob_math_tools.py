"""
Bob Math Tools plugin.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_math_tools",
    "description": "Quick guide to Bob's math and calculation actions.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return """BOB // ECHO-7 MATH TOOLS
- Calculate: calculator / math_eval (where available)
- Convert: unit_convert, hex_rgb, base/number format actions
- Stats: extract_numbers, word_count, csv sort/filter helpers
- Generate: random_id, random_password, random_hex_color
- Tip: be explicit with units and decimal separators."""
