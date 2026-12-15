"""Sweden free-camera catalogue -> map data and standalone HTML.

The live map (dashboard/static/world_map.html) loads ``sweden_cameras.js`` with
a plain script tag. That works both through the FastAPI ``/static`` mount and
through the ``file://`` fallback used by the embedded browser, so the curated
Swedish catalogue is available even when the dashboard or the CDN is offline.

This module is the single writer of that generated file. Data in
``sweden_cameras.json`` is treated as untrusted input: every value is validated
and HTML-escaped before it reaches a document.
"""

from __future__ import annotations

import html
import json
import math
import re
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
CATALOG_PATH = BASE_DIR / "sweden_cameras.json"
STATIC_DIR = BASE_DIR / "dashboard" / "static"
SCRIPT_PATH = STATIC_DIR / "sweden_cameras.js"
STANDALONE_PATH = STATIC_DIR / "sweden_cameras.html"

_SOURCE = "Sveriges gratiskameror"
_SOURCE_ID = "sweden"

_TYPE_LABELS = {
    "public_transport": "Kollektivtrafik",
    "government": "Offentlig byggnad",
    "historic_site": "Historisk plats",
    "historic_district": "Historisk stadsdel",
    "museum": "Museum",
    "bridge": "Bro",
    "bridge_area": "Trafikbro",
    "airport": "Flygplats",
    "park": "Park",
    "shopping_center": "Köpcentrum",
    "traffic": "Trafikkamera",
    "webcam": "Webbkamera",
}

_SLUG_RE = re.compile(r"[^a-z0-9]+")


def _text(value: Any, fallback: str = "") -> str:
    """Return a safe, single-line string for a catalogue value."""
    if value is None:
        return fallback
    return " ".join(str(value).split())


def _slug(value: str) -> str:
    return _SLUG_RE.sub("-", value.lower()).strip("-") or "kamera"


def load_sweden_cameras(path: str | Path | None = None) -> dict[str, Any]:
    """Read and minimally validate the curated Sweden camera catalogue."""
    target = Path(path) if path is not None else CATALOG_PATH
    with target.open("r", encoding="utf-8-sig") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError("sweden_cameras.json must contain a JSON object")
    if not isinstance(data.get("sweden_camera_locations"), list):
        raise ValueError("sweden_cameras.json: sweden_camera_locations must be a list")
    return data


def normalise_camera_entries(data: dict[str, Any]) -> list[dict[str, Any]]:
    """Turn catalogue rows into the record shape used by the live map.

    Rows without finite coordinates are skipped. Rows outside Sweden are kept
    with their real ``country`` so the UI can exclude them from Swedish totals
    without silently deleting catalogue data.
    """
    entries: list[dict[str, Any]] = []
    for raw in data.get("sweden_camera_locations", []):
        if not isinstance(raw, dict):
            continue
        coordinates = raw.get("coordinates")
        if not isinstance(coordinates, dict):
            continue
        try:
            lat = float(coordinates.get("latitude"))
            lng = float(coordinates.get("longitude"))
        except (TypeError, ValueError):
            continue
        if not (math.isfinite(lat) and math.isfinite(lng)):
            continue
        if not (-90.0 <= lat <= 90.0 and -180.0 <= lng <= 180.0):
            continue

        name = _text(raw.get("name"), "Namnlös kamera")
        location = _text(raw.get("location"))
        kind = _text(raw.get("type"), "public_camera")
        status = _text(raw.get("status"), "available")
        notes = _text(raw.get("notes"))
        region = re.split(r"[(,]", location, maxsplit=1)[0].strip()

        entries.append({
            "id": "sweden-" + _slug(name),
            "name": name,
            "lat": lat,
            "lng": lng,
            "latText": f"{lat:.4f}",
            "lngText": f"{lng:.4f}",
            "location": location,
            "region": region,
            "country": _text(raw.get("country"), "SE").upper(),
            "type": kind,
            "cameraType": _TYPE_LABELS.get(kind, kind.replace("_", " ").title()),
            "status": status,
            "notes": notes,
            "description": (
                f"{notes} · {location}. Kartpositionen är ortens ungefärliga centrum. "
                "Källan avgör om en offentlig bild finns att visa."
            ).strip(),
            "source": _SOURCE,
            "sourceId": _SOURCE_ID,
            "sourceUrl": _text(raw.get("source_url")),
            "previewUrl": "",
            "kind": _SOURCE_ID,
        })
    return entries


def generate_sweden_camera_script(data: dict[str, Any] | None = None) -> str:
    """Generate the JavaScript file consumed by the live map."""
    catalogue = data if data is not None else load_sweden_cameras()
    payload = {
        "catalogVersion": _text(catalogue.get("catalog_version"), "2.7.0"),
        "attribution": _text(catalogue.get("attribution")),
        "generatedBy": "core/map_html_generator.py",
        "locations": normalise_camera_entries(catalogue),
        "sourceProjects": catalogue.get("open_source_camera_projects_sweden", []),
    }
    dumped = json.dumps(payload, ensure_ascii=False, indent=2)
    # A literal '<' inside a JSON string can close the surrounding script tag.
    dumped = dumped.replace("<", "\\u003c")
    return (
        "/* Generated from sweden_cameras.json by core/map_html_generator.py. "
        "Do not edit by hand. */\n"
        "window.BOB_SWEDEN_CAMERAS = " + dumped + ";\n"
    )


def write_sweden_camera_script(
    out_path: str | Path | None = None,
    data: dict[str, Any] | None = None,
) -> Path:
    """Write ``sweden_cameras.js`` next to the live map; return its path."""
    target = Path(out_path) if out_path is not None else SCRIPT_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(generate_sweden_camera_script(data), encoding="utf-8")
    return target


def generate_sweden_camera_html(data: dict[str, Any] | None = None) -> str:
    """Build the optional standalone card view (no network dependencies)."""
    catalogue = data if data is not None else load_sweden_cameras()
    locations = normalise_camera_entries(catalogue)
    swedish = [camera for camera in locations if camera["country"] == "SE"]

    cards: list[str] = []
    for camera in locations:
        name = html.escape(camera["name"])
        status = html.escape(camera["status"])
        camera_type = html.escape(camera["cameraType"])
        notes = html.escape(camera["notes"] or "-")
        place = html.escape(camera["location"] or "-")
        coords = html.escape(f"{camera['latText']}, {camera['lngText']}")
        flag = "SE" if camera["country"] == "SE" else html.escape(camera["country"])
        link = ""
        if camera["sourceUrl"]:
            url = html.escape(camera["sourceUrl"], quote=True)
            link = f'<a class="source" href="{url}" rel="noopener noreferrer" target="_blank">Offentlig källa ↗</a>'
        cards.append(
            '<article class="card">'
            f'<h3>{name}</h3><div class="meta"><span class="tag {status}">{status}</span>'
            f'<span class="tag">{camera_type}</span><span class="tag">{flag}</span></div>'
            f'<p>{notes}</p><p class="muted">{place}</p>'
            f'<code>{coords}</code>{link}</article>'
        )

    attribution = html.escape(_text(catalogue.get("attribution")))
    card_html = "\n      ".join(cards) or "<p>Inga kameror i katalogen.</p>"
    version = html.escape(_text(catalogue.get("catalog_version"), "2.7.0"))

    return f"""<!doctype html>
<html lang="sv">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>BOB · ECHO-7 — Sveriges gratiskameror</title>
  <style>
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; padding: 24px; background: #020a10; color: #d7edf5;
           font: 13px "Courier New", monospace; }}
    h1 {{ color: #00e1ff; margin: 0 0 8px; }}
    p.lead {{ color: #8ba9b7; margin: 0 0 20px; }}
    .grid {{ display: grid; gap: 14px;
             grid-template-columns: repeat(auto-fill, minmax(310px, 1fr)); }}
    .card {{ background: #04131d; border: 1px solid #1b4358; border-radius: 8px; padding: 16px; }}
    .card h3 {{ margin: 0 0 10px; font-size: 15px; color: #4effad; }}
    .meta {{ display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }}
    .tag {{ border: 1px solid #1b4358; border-radius: 10px; padding: 2px 8px; font-size: 11px; }}
    .tag.available {{ color: #4effad; border-color: #4effad; }}
    .muted {{ color: #8ba9b7; }}
    code {{ display: block; margin: 10px 0; color: #00e1ff; }}
    a.source {{ color: #ffb454; }}
    footer {{ color: #8ba9b7; font-size: 11px; margin-top: 24px; line-height: 1.6; }}
  </style>
</head>
<body>
  <h1>BOB · ECHO-7 — Sveriges gratiskameror</h1>
  <p class="lead">Katalog v{version} · {len(swedish)} svenska platser · {len(locations)} poster totalt.
     Öppna den interaktiva kartan för trafik-, webb- och filtrering i realtid.</p>
  <section class="grid">
      {card_html}
  </section>
  <footer>{attribution}</footer>
</body>
</html>
"""


def refresh_map_data(base_dir: str | Path | None = None) -> dict[str, Any]:
    """Regenerate both derived files and return a small report."""
    root = Path(base_dir) if base_dir is not None else BASE_DIR
    catalogue = load_sweden_cameras(root / "sweden_cameras.json")
    locations = normalise_camera_entries(catalogue)
    script = write_sweden_camera_script(root / "dashboard" / "static" / "sweden_cameras.js", catalogue)
    standalone = root / "dashboard" / "static" / "sweden_cameras.html"
    standalone.parent.mkdir(parents=True, exist_ok=True)
    standalone.write_text(generate_sweden_camera_html(catalogue), encoding="utf-8")
    return {
        "catalog_version": _text(catalogue.get("catalog_version"), "2.7.0"),
        "entries": len(locations),
        "swedish_entries": sum(1 for camera in locations if camera["country"] == "SE"),
        "script": str(script),
        "standalone": str(standalone),
    }


if __name__ == "__main__":
    print(json.dumps(refresh_map_data(), ensure_ascii=False, indent=2))
