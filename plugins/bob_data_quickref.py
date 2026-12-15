"""
Bob Data Quickref plugin.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_data_quickref",
    "description": "Quick reference for Bob data transformation actions.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return """BOB // ECHO-7 DATA QUICKREF
- JSON: json_validate/json_pretty/json_type/json_path_get/json_pick/json_remove_nulls/json_merge_patch
- CSV: csv_head/csv_tail/csv_columns/csv_get_column/csv_sort_by_column/csv_to_markdown
- Text: text_split/text_clean/text_dedupe_lines/text_title_case/case conversions
- Encode: url_encode_decode, base64 tools, hash tools
- Tip: validate first, transform second, then export."""
