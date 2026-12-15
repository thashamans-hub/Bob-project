"""
Bob Data Toolkit plugin.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_data_toolkit",
    "description": "Overview of Bob/ECHO-7 data conversion and inspection tools.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return (
        "BOB // ECHO-7 DATA TOOLKIT\n"
        "- JSON: json_tool/json_get/json_keys/json_flatten/json_merge/json_sort_keys/json_to_csv\n"
        "- CSV: csv_preview/csv_to_json/json_to_csv\n"
        "- Files: file_stats/file_tail/path_info/hash_file/xml_read/toml_read/ini_read\n"
        "- Text: extract_emails/extract_urls/word_frequency/line_grep/text_diff"
    )
