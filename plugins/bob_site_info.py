"""
Bob Site Info plugin.
"""
from __future__ import annotations

from pathlib import Path

PLUGIN = {
    "name": "bob_site_info",
    "description": "Info about Bob's static landing site and deployment readiness.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    base = Path(__file__).resolve().parent.parent
    site = base / "site" / "index.html"
    netlify = base / "site" / "netlify.toml"
    return (
        "BOB // ECHO-7 SITE INFO\n"
        f"- site/index.html: {'READY' if site.exists() else 'MISSING'}\n"
        f"- site/netlify.toml: {'READY' if netlify.exists() else 'MISSING'}\n"
        "- Target: https://gaggo-projects.netlify.app/\n"
        "- Deploy: npx netlify-cli deploy --dir=site --prod (requires Netlify auth/site link)"
    )