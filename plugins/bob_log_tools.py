"""
Bob Log Tools plugin.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_log_tools",
    "description": "Quick guide for Bob log/diagnostic actions.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return """BOB // ECHO-7 LOG TOOLS
- Recent files: recent_files path=logs ext=.log
- Read/tail: file_tail / read_file (use small ranges)
- Count: file_line_count, word_count
- Filter: lines_filter, text_dedupe_lines
- Health: bob_quick_health, bob_diagnostics, bob_status_report
- Tip: exclude secrets; never expose api_keys.json/.env contents."""
