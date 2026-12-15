"""
Bob File Quickref plugin.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_file_quickref",
    "description": "Quick reference for Bob file/path actions.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return """BOB // ECHO-7 FILE QUICKREF
- Path: file_basename, file_extension, path_info (where available)
- Inspect: file_stats, file_line_count, file_hash_sha256, recent_files, dir_size
- Read: read_file, file_tail, csv_head/csv_tail
- Organize: list_chunk, lines_filter, text_dedupe_lines
- Safety: confirm before destructive file ops."""
