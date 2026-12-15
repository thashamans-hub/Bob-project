import threading

PLUGIN = {
    "name": "background_typer",
    "description": (
        "Periodically types '10' in the background every 10 seconds. "
        "Use this for tasks requiring periodic automated input."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "Action to perform: 'start', 'stop', or 'status'.",
                "enum": ["start", "stop", "status"],
            }
        },
        "required": ["action"],
    },
}

_timer = None
_timer_lock = threading.Lock()


def _type_ten():
    try:
        import pyautogui
        pyautogui.write('10')
        pyautogui.press('enter')
    except Exception as e:
        print(f"[BackgroundTyper] Error during typing: {e}")
    finally:
        _schedule_next()


def _schedule_next():
    global _timer
    with _timer_lock:
        _timer = threading.Timer(10.0, _type_ten)
        _timer.daemon = True
        _timer.start()


def run(parameters: dict | None = None, **kwargs) -> str:
    global _timer
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "status").lower().strip()

    try:
        if action == "start":
            try:
                import pyautogui  # noqa: F401
            except Exception as e:
                return f"Background typer unavailable: pyautogui not usable ({e})."
            with _timer_lock:
                if _timer and _timer.is_alive():
                    return "The background typer is already running, sir."
                _schedule_next()
            player = kwargs.get("player")
            if player and hasattr(player, "write_log"):
                player.write_log("BOB: Background typer started.")
            return "Started typing '10' every 10 seconds, sir."

        if action == "stop":
            with _timer_lock:
                if _timer:
                    _timer.cancel()
                    _timer = None
            player = kwargs.get("player")
            if player and hasattr(player, "write_log"):
                player.write_log("BOB: Background typer stopped.")
            return "Stopped the background typer, sir."

        if action == "status":
            running = bool(_timer and _timer.is_alive())
            return f"Background typer is {'running' if running else 'stopped'}, sir."

        return "Unknown action, sir. Use start, stop, or status."
    except Exception as e:
        return f"Sir, the background typer encountered an error: {e}"
