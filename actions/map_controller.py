"""Control Bob's live map from a tool call or a voice command."""

from __future__ import annotations

import json
from typing import Any, Callable


def _run_on_ui(player: Any, fn: Callable[[], None]) -> bool:
    """Run a callable on the Qt UI thread when possible.

    Actions run on worker threads, which have no Qt event loop. The UI exposes
    a queued-signal bridge (``run_on_ui_thread``); ``QTimer.singleShot`` from a
    worker would never fire. Fall back to QTimer/direct only for test doubles.
    """
    bridge = getattr(player, "run_on_ui_thread", None)
    if callable(bridge):
        try:
            if bridge(fn):
                return True
        except Exception:
            pass
    try:
        from PyQt6.QtCore import QTimer

        QTimer.singleShot(0, fn)
        return True
    except Exception:
        try:
            fn()
            return True
        except Exception:
            return False


def _js(player: Any, code: str) -> bool:
    """Run JavaScript in the embedded map, if a map view exists."""
    try:
        view = getattr(player, "_world_map_view", None)
        if view is None:
            return False
        view.page().runJavaScript(code)
        return True
    except Exception:
        return False


def _open_map(player: Any) -> None:
    if not bool(getattr(player, "_map_btn").isChecked()):
        getattr(player, "_map_btn").setChecked(True)
        getattr(player, "_toggle_world_map")(True)


def _set_value(player: Any, element_id: str, value: str, event: str = "input") -> None:
    """Set a map input and fire the event its listeners expect."""
    _js(player, (
        f"(()=>{{const el=document.getElementById({json.dumps(element_id)});"
        f"if(!el)return;el.value={json.dumps(value)};"
        f"el.dispatchEvent(new Event({json.dumps(event)},{{bubbles:true}}));}})()"
    ))


def _click(player: Any, element_id: str) -> None:
    _js(player, f"document.getElementById({json.dumps(element_id)})?.click();")


def _catalog_counts() -> str:
    try:
        from core.map_html_generator import load_sweden_cameras, normalise_camera_entries

        entries = normalise_camera_entries(load_sweden_cameras())
        swedish = sum(1 for item in entries if item["country"] == "SE")
        return f"{swedish} svenska / {len(entries)} poster"
    except Exception as exc:
        return f"okänd ({exc})"


def map_controller(*args: Any, **kwargs: Any) -> str:
    """File-backed action handler for the live map."""
    params = args[0] if args and isinstance(args[0], dict) else {}
    params = {**params, **kwargs}
    action = str(params.get("action") or params.get("mode") or "toggle").strip().lower()
    player = params.get("player") or params.get("ui")

    if player is None:
        return "Map controller: UI not available."

    if not hasattr(player, "_toggle_world_map") or not hasattr(player, "_map_btn"):
        return "Map controller: map UI is not available in this build."

    if action in {"status"}:
        try:
            opened = bool(getattr(player, "_map_btn").isChecked())
            has_view = bool(getattr(player, "_world_map_view", None))
            return (f"Map status: {'open' if opened else 'closed'}; "
                    f"webengine={'yes' if has_view else 'no'}; "
                    f"sweden_catalog={_catalog_counts()}.")
        except Exception as exc:
            return f"Map status failed: {exc}"

    if action in {"open", "show"}:
        _run_on_ui(player, lambda: _open_map(player))
        return "Opening live map."
    if action in {"close", "hide"}:
        def _close() -> None:
            getattr(player, "_map_btn").setChecked(False)
            getattr(player, "_toggle_world_map")(False)

        _run_on_ui(player, _close)
        return "Closing live map."
    if action in {"toggle"}:
        def _toggle() -> None:
            button = getattr(player, "_map_btn")
            new_state = not bool(button.isChecked())
            button.setChecked(new_state)
            getattr(player, "_toggle_world_map")(new_state)

        _run_on_ui(player, _toggle)
        return "Toggling live map."
    if action in {"reload", "refresh"}:
        def _reload() -> None:
            _open_map(player)
            view = getattr(player, "_world_map_view", None)
            if view is not None:
                try:
                    view.reload()
                except Exception:
                    pass

        _run_on_ui(player, _reload)
        return "Reloading live map."
    if action in {"all", "all_cameras", "show_all"}:
        def _all() -> None:
            _open_map(player)
            _click(player, "allCameras")

        _run_on_ui(player, _all)
        return "Showing all cameras on the map."
    if action in {"sweden", "sweden_cameras", "all_sweden"}:
        def _sweden() -> None:
            _open_map(player)
            _click(player, "swedenCameras")

        _run_on_ui(player, _sweden)
        return "Showing Sweden's free cameras on the map."
    if action in {"search", "find", "filter"}:
        query = str(params.get("query") or params.get("value") or params.get("text") or "")
        filter_name = str(params.get("filter") or "").strip().lower()

        def _search() -> None:
            _open_map(player)
            if query:
                _set_value(player, "cameraSearch", query)
            if filter_name:
                _js(player, (
                    f"(()=>{{const cb=document.querySelector("
                    f"'[data-filter=\"{filter_name}\"]');"
                    f"if(cb){{cb.checked=true;cb.dispatchEvent(new Event('change',{{bubbles:true}}));}}}})()"
                ))
            _click(player, "fitCameras")

        _run_on_ui(player, _search)
        return f"Filtering map cameras by {query or filter_name or 'current filters'}."
    if action in {"region"}:
        region = str(params.get("region") or params.get("value") or "SE")

        def _region() -> None:
            _open_map(player)
            _set_value(player, "cameraRegion", region, "change")

        _run_on_ui(player, _region)
        return f"Selecting map region {region}."
    if action in {"source"}:
        source = str(params.get("source") or params.get("value") or "all")

        def _source() -> None:
            _open_map(player)
            _set_value(player, "cameraSource", source, "change")

        _run_on_ui(player, _source)
        return f"Selecting camera source {source}."
    if action in {"export", "geojson"}:
        def _export() -> None:
            _open_map(player)
            _click(player, "exportCameras")

        _run_on_ui(player, _export)
        return "Exporting matching cameras as GeoJSON."
    if action in {"home", "landskrona"}:
        def _home() -> None:
            _open_map(player)
            _click(player, "homeButton")

        _run_on_ui(player, _home)
        return "Centring the map on Landskrona."
    if action in {"favorites", "favourites", "favs"}:
        def _favs() -> None:
            _open_map(player)
            _js(player, "(()=>{const cb=document.getElementById('onlyFavorites'); if(cb){cb.checked=true; cb.dispatchEvent(new Event('change',{bubbles:true}));}})()")
        _run_on_ui(player, _favs)
        return "Showing favorite cameras on the map."
    if action in {"clear", "clear_filters", "reset"}:
        def _clear() -> None:
            _open_map(player)
            _click(player, "clearCameraFilters")
        _run_on_ui(player, _clear)
        return "Clearing map filters."
    if action in {"baselayer", "layer", "style"}:
        layer = str(params.get("layer") or params.get("value") or params.get("baselayer") or "street").strip().lower()
        allowed = {"street","topo","satellite","dark","light"}
        if layer not in allowed:
            layer = "street"
        def _layer() -> None:
            _open_map(player)
            _set_value(player, "baseLayer", layer, "change")
        _run_on_ui(player, _layer)
        return f"Setting map base layer to {layer}."
    if action in {"goto", "go_to", "flyto"}:
        try:
            lat = float(params.get("lat") or params.get("latitude"))
            lng = float(params.get("lng") or params.get("lon") or params.get("longitude"))
            zoom = int(float(params.get("zoom") or 12))
        except Exception:
            return "Map goto requires lat/lng (and optional zoom)."
        def _goto() -> None:
            _open_map(player)
            _js(player, f"if(window.map){{window.map.flyTo([{lat},{lng}], {max(1,min(20,zoom))});}}")
        _run_on_ui(player, _goto)
        return f"Moving map to {lat},{lng} zoom {zoom}."
    if action in {"cluster", "clusters"}:
        value = str(params.get("value") or params.get("mode") or "toggle").strip().lower()
        js = {
            "on":"true","off":"false","toggle":"!(document.getElementById('clusterToggle')?.checked)"
        }.get(value, "!(document.getElementById('clusterToggle')?.checked)")
        def _cluster() -> None:
            _open_map(player)
            _js(player, f"(()=>{{const cb=document.getElementById('clusterToggle'); if(!cb) return; cb.checked={js}; cb.dispatchEvent(new Event('change',{{bubbles:true}}));}})()")
        _run_on_ui(player, _cluster)
        return f"Map clusters {value}."
    if action in {"copy_view", "copyview"}:
        def _copy_view() -> None:
            _open_map(player)
            _click(player, "copyMapView")
        _run_on_ui(player, _copy_view)
        return "Copying current map view link."
    if action in {"reset_view", "resetview", "reset_map"}:
        def _reset_view() -> None:
            _open_map(player)
            _click(player, "resetViewBtn")
        _run_on_ui(player, _reset_view)
        return "Resetting map view."
    if action in {"only_image", "with_image", "has_image", "images_only"}:
        value = str(params.get("value") or params.get("mode") or "toggle").strip().lower()
        js_val = {"on": "true", "off": "false", "toggle": "!(document.getElementById('onlyWithImage')?.checked)"}.get(value, "!(document.getElementById('onlyWithImage')?.checked)")
        def _only_image() -> None:
            _open_map(player)
            _js(player, f"(()=>{{const cb=document.getElementById('onlyWithImage'); if(!cb) return; cb.checked={js_val}; cb.dispatchEvent(new Event('change',{{bubbles:true}}));}})()")
        _run_on_ui(player, _only_image)
        return f"Map only-image filter {value}."

    return ("Unknown map action. Use: open, close, toggle, reload, status, all, "
            "sweden, search, region, source, export, home, favorites, clear, baselayer, goto, cluster, copy_view, reset_view, only_image.")


TOOL = {
    "name": "map_controller",
    "description": (
        "Control Bob's live map: open, close, toggle, reload, status, all "
        "cameras, Sweden's free cameras, search/filter, region, source, "
        "GeoJSON export, home, favorites, clear filters, base layer, goto, cluster, copy view, reset view, and only-image filter."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": (
                    "open | close | toggle | reload | status | all | sweden | "
                    "search | region | source | export | home | favorites | clear | baselayer | goto | cluster | copy_view | reset_view | only_image"
                ),
            },
            "query": {"type": "STRING", "description": "Camera search text."},
            "filter": {"type": "STRING", "description": "Layer name to enable."},
            "region": {"type": "STRING", "description": "Region slug or SE."},
            "layer": {"type": "STRING", "description": "Base layer: street, topo, satellite, dark, light."},
            "lat": {"type": "NUMBER", "description": "Latitude for goto."},
            "lng": {"type": "NUMBER", "description": "Longitude for goto."},
            "zoom": {"type": "INTEGER", "description": "Zoom for goto."},
            "mode": {"type": "STRING", "description": "cluster mode: on/off/toggle."},
            "source": {"type": "STRING", "description": "trafikverket | webcamcollections | custom | sweden | all"},
        },
        "required": ["action"],
    },
    "handler": map_controller,
}
