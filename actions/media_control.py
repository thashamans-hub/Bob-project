from __future__ import annotations

import sys


# Windows virtual-key codes for media keys
_VK = {
    "play_pause": 0xB3,
    "next": 0xB0,
    "prev": 0xB1,
    "stop": 0xB2,
    "mute": 0xAD,
    "volume_up": 0xAF,
    "volume_down": 0xAE,
}


def _send_vk(vk: int) -> None:
    import ctypes
    user32 = ctypes.windll.user32
    KEYEVENTF_EXTENDEDKEY = 0x0001
    KEYEVENTF_KEYUP = 0x0002
    user32.keybd_event(vk, 0, KEYEVENTF_EXTENDEDKEY, 0)
    user32.keybd_event(vk, 0, KEYEVENTF_EXTENDEDKEY | KEYEVENTF_KEYUP, 0)


def media_control(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "").strip().lower().replace("-", "_").replace(" ", "_")
    steps = int(params.get("steps") or 1)
    steps = max(1, min(steps, 20))

    if sys.platform != "win32":
        return "media_control currently supports Windows only."
    if not action:
        return "Missing action. Use: play_pause, next, prev, stop, mute, volume_up, volume_down."

    aliases = {
        "play": "play_pause", "pause": "play_pause", "toggle": "play_pause",
        "next_track": "next", "previous": "prev", "prev_track": "prev",
        "vol_up": "volume_up", "vol_down": "volume_down", "volume_mute": "mute",
    }
    action = aliases.get(action, action)
    if action not in _VK:
        return f"Unknown action '{action}'. Use: {', '.join(sorted(_VK.keys()))}."

    try:
        for _ in range(steps if action in {"volume_up", "volume_down"} else 1):
            _send_vk(_VK[action])
        return f"Media action executed: {action}" + (f" x{steps}" if action in {"volume_up","volume_down"} else "") + "."
    except Exception as e:
        return f"Media control failed: {e}"


TOOL = {
    "name": "media_control",
    "description": "Control system media playback and volume on Windows (play/pause, next/prev, mute, volume up/down).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "play_pause|next|prev|stop|mute|volume_up|volume_down"},
            "steps": {"type": "INTEGER", "description": "For volume_up/volume_down, number of steps (1-20, default 1)"},
        },
        "required": ["action"],
    },
    "handler": media_control,
}
