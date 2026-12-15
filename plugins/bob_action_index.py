"""
Bob Action Index plugin - quick categorized view of Bob actions/tools.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_action_index",
    "description": "Show a Bob/ECHO-7 categorized index of common actions and capabilities.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return (
        "BOB // ECHO-7 ACTION INDEX\n"
        "System: system_monitor, battery_status, disk_usage, process_manager, env_info, path_info\n"
        "Data/Text: json_tool, json_get, json_flatten, regex_tools, text_tools, line_tools, base64_tools, hash_text\n"
        "Time/Convert: datetime_tools, epoch_tools, time_until, unit_converter, base_convert, size_format\n"
        "Web/Net: web_search, network_tools, url_tools, url_build, weather_report\n"
        "Smart Home/UI: google_home, wallpaper_manager, map_controller, bob_diagnostics"
    )
