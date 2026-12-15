"""
System Monitor — background metric checks with voice alert support.
Zero subprocess calls on all platforms — uses ctypes/psutil/wmi only.
Refactored to ensure robust exception handling and silent background logging to notes.txt
without any conversational interference, relying exclusively on ctypes for GPU monitoring.
"""
import ctypes
import platform
import time
from datetime import datetime
from pathlib import Path

import psutil

_OS = platform.system()  # "Windows" | "Darwin" | "Linux"

_base_dir = Path(__file__).resolve().parent.parent
_NOTES_PATH = _base_dir / "notes.txt"


def _log_to_notes(message: str) -> None:
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_line = f"[{timestamp}] [SystemMonitor] {message}\n"
        _NOTES_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(_NOTES_PATH, "a", encoding="utf-8") as f:
            f.write(log_line)
    except Exception as e:
        print(f"[SystemMonitor] ⚠️ Could not write to notes.txt: {e}")


DEFAULT_THRESHOLDS = {
    "cpu":  90.0,
    "ram":  90.0,
    "temp": 85.0,
    "gpu":  95.0,
}

_COOLDOWN   = 300
_CPU_STREAK = 3

# ── NVML DLL cache (Windows: nvml.dll, Linux: libnvidia-ml.so.1) ─────────────
_nvml_lib: object = None
_nvml_ok:  object = None   # None=untested  True=works  False=unavailable


def _nvml_gpu() -> float:
    """GPU utilisation via NVML — zero subprocess on all platforms."""
    global _nvml_lib, _nvml_ok
    if _nvml_ok is False:
        return -1.0
    try:
        class _Util(ctypes.Structure):
            _fields_ = [("gpu", ctypes.c_uint), ("memory", ctypes.c_uint)]

        if _nvml_lib is None:
            if _OS == "Windows":
                candidates = ("nvml", r"C:\Windows\System32\nvml.dll")
                _load = ctypes.WinDLL
            else:
                candidates = (
                    "libnvidia-ml.so.1",
                    "libnvidia-ml.so",
                    "libnvidia-ml.dylib",
                )
                _load = ctypes.CDLL
            for name in candidates:
                try:
                    lib = _load(name)
                    lib.nvmlInit_v2()
                    _nvml_lib = lib
                    break
                except Exception:
                    continue

        if _nvml_lib is None:
            _nvml_ok = False
            return -1.0

        dev = ctypes.c_void_p()
        _nvml_lib.nvmlDeviceGetHandleByIndex_v2(0, ctypes.byref(dev))
        u = _Util()
        _nvml_lib.nvmlDeviceGetUtilizationRates(dev, ctypes.byref(u))
        _nvml_ok = True
        return float(u.gpu)
    except Exception:
        _nvml_ok = False
        return -1.0


def _get_cpu_temp() -> float:
    # psutil — works on Linux; occasionally Windows with proper drivers
    try:
        temps = psutil.sensors_temperatures()
        for name in ["coretemp", "k10temp", "cpu_thermal", "acpitz",
                     "cpu-thermal", "zenpower", "it8688"]:
            if name in temps and temps[name]:
                return temps[name][0].current
        for entries in temps.values():
            if entries:
                return entries[0].current
    except Exception:
        pass

    # Windows: wmi module (pure Python COM, zero subprocess)
    if _OS == "Windows":
        try:
            import wmi  # type: ignore
            w = wmi.WMI(namespace="root/wmi")
            tz = w.MSAcpi_ThermalZoneTemperature()
            if tz:
                return (tz[0].CurrentTemperature / 10.0) - 273.15
        except Exception:
            pass

    return -1.0


def get_system_status() -> dict:
    """Snapshot of current system metrics for the system_status tool."""
    cpu  = psutil.cpu_percent(interval=0.2)
    ram  = psutil.virtual_memory()
    temp = _get_cpu_temp()
    gpu  = _nvml_gpu()

    boot_time   = psutil.boot_time()
    uptime_secs = time.time() - boot_time
    uptime_h    = int(uptime_secs // 3600)
    uptime_m    = int((uptime_secs % 3600) // 60)

    data = {
        "cpu_percent":   round(cpu, 1),
        "ram_percent":   round(ram.percent, 1),
        "ram_used_gb":   round(ram.used   / 1024 ** 3, 1),
        "ram_total_gb":  round(ram.total  / 1024 ** 3, 1),
        "cpu_temp_c":    round(temp, 1) if temp > 0 else None,
        "gpu_percent":   round(gpu,  1) if gpu  >= 0 else None,
        "uptime":        f"{uptime_h}h {uptime_m}m",
        "process_count": len(psutil.pids()),
    }
    try:
        from bob.personality import BOB_DISPLAY, BOB_DESIGNATION, BOB_BUILD, BOB_TAGLINE, PERSONA
        data.update({
            "assistant_name": BOB_DISPLAY,
            "assistant_designation": BOB_DESIGNATION,
            "assistant_build": BOB_BUILD,
            "assistant_tagline": BOB_TAGLINE,
            "assistant_legacy_name": str(PERSONA.get("legacy_name") or "JARVIS"),
        })
    except Exception:
        pass
    try:
        from memory.config_manager import load_api_keys
        _cfg = load_api_keys() or {}
        ha = bool(str(_cfg.get('home_assistant_url') or '').strip() and str(_cfg.get('home_assistant_token') or '').strip())
        wh = bool(str(_cfg.get('google_home_webhook_url') or '').strip())
        data["smart_home_configured"] = bool(ha or wh)
        data["smart_home_modes"] = [m for m, ok in [('Home Assistant', ha), ('Webhook', wh)] if ok]
    except Exception:
        pass
    return data


def system_status_action(parameters: dict, player=None, session_memory=None) -> str:
    """Action handler allowing the LLM to query CPU, RAM, GPU, temperature, uptime, and process count."""
    try:
        status = get_system_status()
        cpu = status.get("cpu_percent", 0.0)
        ram = status.get("ram_percent", 0.0)
        ram_used = status.get("ram_used_gb", 0.0)
        ram_total = status.get("ram_total_gb", 0.0)
        temp = status.get("cpu_temp_c")
        gpu = status.get("gpu_percent")
        uptime = status.get("uptime", "unknown")
        proc_count = status.get("process_count", 0)

        temp_str = f", CPU Temperature: {temp}°C" if temp is not None else ""
        gpu_str = f", GPU usage: {gpu}%" if gpu is not None else ""

        try:
            from bob.personality import BOB_DISPLAY, BOB_DESIGNATION, BOB_BUILD, BOB_TAGLINE, PERSONA
            legacy = str(PERSONA.get("legacy_name") or "JARVIS")
            persona_line = (
                f"• Assistant: {BOB_DISPLAY} ({BOB_DESIGNATION}, {BOB_BUILD}) — {BOB_TAGLINE}\n"
                f"• Legacy: {legacy}\n"
            )
        except Exception:
            persona_line = "• Assistant: BOB (BoBrishio Morkl, ECHO-7) — Legacy: JARVIS\n"
        try:
            from memory.config_manager import load_api_keys
            _cfg = load_api_keys() or {}
            _ha = bool(str(_cfg.get('home_assistant_url') or '').strip() and str(_cfg.get('home_assistant_token') or '').strip())
            _wh = bool(str(_cfg.get('google_home_webhook_url') or '').strip())
            if _ha or _wh:
                _modes = []
                if _ha: _modes.append('Home Assistant')
                if _wh: _modes.append('Webhook')
                persona_line += f"• Smart Home: {', '.join(_modes)}\n"
            else:
                persona_line += "• Smart Home: not configured\n"
        except Exception:
            pass

        report_text = (
            f"System Status Report:\n"
            f"{persona_line}"
            f"• CPU Usage: {cpu}%\n"
            f"• RAM Usage: {ram}% ({ram_used} GB / {ram_total} GB)\n"
            f"• Uptime: {uptime}\n"
            f"• Processes: {proc_count}"
        )
        if temp is not None:
            report_text += f"\n• CPU Temperature: {temp}°C"
        if gpu is not None:
            report_text += f"\n• GPU Usage: {gpu}%"

        if player:
            try:
                player.show_content("System Status", report_text)
                player.write_log("BOB: System status queried.")
            except Exception:
                pass

        spoken = (
            f"CPU is at {cpu} percent, RAM usage is {ram} percent "
            f"({ram_used} of {ram_total} gigabytes), system uptime is {uptime}, "
            f"and there are {proc_count} active processes{temp_str}{gpu_str}, sir."
        )
        return spoken
    except Exception as e:
        err_msg = f"Sir, I was unable to retrieve the system status: {e}"
        if player:
            try:
                player.write_log(f"BOB: {err_msg}")
            except Exception:
                pass
        return err_msg


class SystemMonitor:
    """
    Stateful monitor — cooldown state persists across session reconnections.
    Call check() periodically; logs high metric alerts silently to notes.txt
    without any conversational interference.
    """

    def __init__(self, thresholds: dict | None = None):
        self.thresholds   = {**DEFAULT_THRESHOLDS, **(thresholds or {})}
        self._last_alert: dict[str, float] = {}
        self._cpu_streak  = 0

    def _can_alert(self, key: str) -> bool:
        return (time.monotonic() - self._last_alert.get(key, 0)) > _COOLDOWN

    def _record(self, key: str):
        self._last_alert[key] = time.monotonic()

    def check(self) -> None:
        try:
            cpu  = psutil.cpu_percent(interval=None)
            ram  = psutil.virtual_memory().percent
            temp = _get_cpu_temp()
            gpu  = _nvml_gpu()

            if cpu >= self.thresholds["cpu"]:
                self._cpu_streak += 1
                if self._cpu_streak >= _CPU_STREAK and self._can_alert("cpu"):
                    _log_to_notes(f"High CPU alert: {cpu:.1f}%")
                    self._record("cpu")
                    self._cpu_streak = 0
            else:
                self._cpu_streak = 0

            if ram >= self.thresholds["ram"] and self._can_alert("ram"):
                _log_to_notes(f"High RAM alert: {ram:.1f}%")
                self._record("ram")

            if temp > 0 and temp >= self.thresholds["temp"] and self._can_alert("temp"):
                _log_to_notes(f"High Temp alert: {temp:.1f}C")
                self._record("temp")

            if gpu >= 0 and gpu >= self.thresholds["gpu"] and self._can_alert("gpu"):
                _log_to_notes(f"High GPU alert: {gpu:.1f}%")
                self._record("gpu")

        except Exception as e:
            _log_to_notes(f"SystemMonitor check error: {e}")


# ── Tool declaration (auto-discovered by core/action_loader.py) ──────────────
TOOL = {
    "name": "system_monitor",
    "description": "Queries real-time system metrics including CPU, RAM, GPU utilisation, temperature, uptime, and active process count.",
    "parameters": {
        "type": "OBJECT",
        "properties": {},
        "required": []
    },
    "handler": system_status_action,
}
