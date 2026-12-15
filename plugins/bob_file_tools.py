"""
Bob File Tools plugin.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_file_tools",
    "description": "Quick guide to Bob's file and workspace actions.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return """BOB // ECHO-7 FILE TOOLS
- Inspect: recent_files, file_stats, dir_size, file_search
- Read/write: read_file, write_file, append_file (use with care)
- Data: csv_to_markdown, csv_get_column, json_pretty, json_validate
- Cleanup: text_dedupe_lines, lines_filter, text_clean
- Tip: use recent_files with ext=.py for quick workspace scans."""
