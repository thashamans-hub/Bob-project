"""Open Bob's live map focused on all Sweden cameras."""

from __future__ import annotations

import json
from typing import Any, Callable


def _run_on_ui(player: Any, fn: Callable[[], None]) -> bool:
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
    try:
        view = getattr(player, "_world_map_view", None)
        if view is None:
            return False
        view.page().runJavaScript(code)
        return True
    except Exception:
        return False


def _open_map(player: Any) -> None:
    btn = getattr(player, "_map_btn", None)
    toggle = getattr(player, "_toggle_world_map", None)
    if btn is not None and toggle is not None and not bool(btn.isChecked()):
        btn.setChecked(True)
        toggle(True)


def map_open_sweden(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    ctx = params.get("ctx") or kwargs.get("ctx") or {}
    player = ctx.get("ui_player") if isinstance(ctx, dict) else None
    if player is None:
        return "UI player not available."

    def _do():
        _open_map(player)
        # reset filters and load all Sweden cameras
        _js(player, r"""(() => {
          const setVal = (id, val, ev='input') => { const el=document.getElementById(id); if(!el) return; el.value=val; el.dispatchEvent(new Event(ev,{bubbles:true})); };
          setVal('cameraRegion','SE','change');
          setVal('cameraSource','all','change');
          setVal('cameraType','all','change');
          setVal('cameraSearch','', 'input');
          ['traffic','webcams','sweden','custom'].forEach(k=>{ const cb=document.querySelector(`[data-filter="${k}"]`); if(cb){cb.checked=true; cb.dispatchEvent(new Event('change',{bubbles:true}));}});
          const btn=document.getElementById('allCameras'); if(btn) btn.click();
        })()""")

    if _run_on_ui(player, _do):
        return "Öppnar livekartan och laddar alla Sveriges gratiskameror."
    return "Kunde inte öppna kartan."


TOOL = {
    "name": "map_open_sweden",
    "description": "Open Bob's live map and load all free cameras in Sweden.",
    "parameters": {"type": "OBJECT", "properties": {}},
    "handler": map_open_sweden,
}
