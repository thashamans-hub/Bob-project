from __future__ import annotations

from pathlib import Path


def open_project_site(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    base = Path(__file__).resolve().parent.parent
    local = base / "site" / "index.html"
    target = "https://gaggo-projects.netlify.app/"
    if local.exists():
        return f"Bob site ready.\nLocal: {local}\nTarget: {target}\n(Use browser/file open in UI; no popup spawned by this action.)"
    return f"Site missing. Expected: {local}\nTarget: {target}"


TOOL = {
    "name": "open_project_site",
    "description": "Report Bob static site local path and target URL.",
    "parameters": {"type": "OBJECT", "properties": {}},
    "handler": open_project_site,
}
