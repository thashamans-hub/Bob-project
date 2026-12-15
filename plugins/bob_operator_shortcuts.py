"""
Bob Operator Shortcuts plugin.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_operator_shortcuts",
    "description": "Operator shortcuts for Bob/ECHO-7 daily use.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return """BOB // ECHO-7 OPERATOR SHORTCUTS
- Status: bob_status_report / bob_quick_health / bob_diagnostics
- Map: map_open_sweden / map_controller action=all,status,reload
- Files: recent_files, file_search, file_stats
- Text/Data: json_pretty, json_validate, csv_to_markdown, lines_filter
- System: system_info, disk_usage, process_list
- Site: open_project_site (local site path + fixed target URL)"""
