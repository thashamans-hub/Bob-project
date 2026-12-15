"""
Bob Command Palette plugin.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_command_palette",
    "description": "Quick command palette for common Bob/ECHO-7 actions.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return """BOB // ECHO-7 COMMAND PALETTE
- Map: open map / show all cameras / reload map / clear filters
- System: system status / battery / disk usage / process list
- Data: json_validate, json_pretty, csv_to_markdown, text_split
- Text: word_count, lines_filter, text_dedupe_lines, markdown_bullets
- Smart Home: google_home status / turn on-off / scene
- Diagnostics: bob_diagnostics / bob_system_quickcheck / bob_release_checklist"""