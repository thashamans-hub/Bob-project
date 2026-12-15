#!/usr/bin/env python3
"""Camera/map preview controller for Bob · ECHO-7.

Exposes one file-backed action, ``camera_map_controller``, with these actions:

* ``detect`` — list every available local camera (index, backend, resolution)
* ``status`` — report the active camera/filter/stream state
* ``start`` — start a stream (in the HUD when a UI is available)
* ``stop`` — stop the stream
* ``filter`` — choose grayscale / enhance / high_contrast / sepia / edge / none
* ``fullscreen`` — toggle or set the preview mode
* ``snapshot`` — save one frame to ``logs/camera_snapshot.jpg``

Only locally attached cameras are probed. No network camera is opened here;
public network feeds belong to the map (``dashboard/static/world_map.html``).
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any, Callable

try:
    import cv2
except Exception:                     # opencv-python is optional at runtime
    cv2 = None

FILTERS = ("none", "enhance", "grayscale", "high_contrast", "sepia", "edge")
_BASE = Path(__file__).resolve().parent.parent


def _backend_options() -> list[tuple[int, str]]:
    """Return (backend_code, human_name) pairs in preference order."""
    import platform

    system = platform.system()
    if system == "Windows":
        names = ("CAP_DSHOW", "CAP_MSMF", "CAP_ANY")
    elif system == "Darwin":
        names = ("CAP_AVFOUNDATION", "CAP_ANY")
    else:
        names = ("CAP_V4L2", "CAP_ANY")
    options: list[tuple[int, str]] = []
    for name in names:
        code = getattr(cv2, name, None) if cv2 is not None else None
        if code is not None and all(code != existing for existing, _ in options):
            options.append((code, name.replace("CAP_", "")))
    if not options:
        options.append((0, "ANY"))
    return options


class CameraMapController:
    """Multi-camera detection, streaming and frame filtering."""

    def __init__(self, camera_base_path: str | Path | None = None) -> None:
        self.base_path = Path(camera_base_path) if camera_base_path else _BASE
        self.camera_index = 0
        self.fullscreen = False
        self.minimize = False
        self.filter_type = "none"
        self.cap: Any = None
        self._running = False
        self._frame_count = 0
        self.on_frame: Callable[[Any], None] | None = None

    # — detection / opening -------------------------------------------------
    def detect_cameras(self, max_index: int = 6) -> list[dict[str, Any]]:
        """Probe camera indexes 0..max_index and return one row per device."""
        if cv2 is None:
            return []
        found: dict[int, dict[str, Any]] = {}
        for index in range(max(0, int(max_index)) + 1):
            for code, label in _backend_options():
                cap = None
                try:
                    cap = cv2.VideoCapture(index, code)
                    if not cap.isOpened():
                        continue
                    found[index] = {
                        "index": index,
                        "backend": label,
                        "backend_code": code,
                        "width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0),
                        "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0),
                        "fps": int(cap.get(cv2.CAP_PROP_FPS) or 0),
                    }
                    break
                except Exception:
                    continue
                finally:
                    if cap is not None:
                        try:
                            cap.release()
                        except Exception:
                            pass
        return [found[index] for index in sorted(found)]

    def open_camera(self, index: int = 0, filter_type: str | None = None) -> bool:
        """Open a camera with the first backend that can actually read it."""
        if cv2 is None:
            return False
        self.close()
        if filter_type is not None:
            self.apply_filter(filter_type)
        for code, _label in _backend_options():
            try:
                cap = cv2.VideoCapture(int(index), code)
            except Exception:
                continue
            if cap is not None and cap.isOpened():
                self.cap = cap
                self.camera_index = int(index)
                try:
                    self.cap.set(cv2.CAP_PROP_FPS, 30)
                except Exception:
                    pass
                try:
                    cv2.setNumThreads(4)
                except Exception:
                    pass
                return True
            try:
                cap.release()
            except Exception:
                pass
        return False

    def close(self) -> None:
        """Release the capture device without raising."""
        self._running = False
        if self.cap is not None:
            try:
                self.cap.release()
            except Exception:
                pass
            self.cap = None

    # — frames / filters ----------------------------------------------------
    def apply_filter(self, filter_type: str) -> bool:
        """Select a frame filter; returns False for an unknown name."""
        name = str(filter_type or "none").strip().lower()
        if name not in FILTERS:
            return False
        self.filter_type = name
        return True

    def _apply_filter(self, frame: Any) -> Any:
        if cv2 is None or self.filter_type in ("none", "enhance"):
            return frame
        try:
            if self.filter_type == "grayscale":
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
            if self.filter_type == "high_contrast":
                lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
                light, a, b = cv2.split(lab)
                light = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8)).apply(light)
                return cv2.cvtColor(cv2.merge((light, a, b)), cv2.COLOR_LAB2BGR)
            if self.filter_type == "sepia":
                tint = frame.copy()
                tint[:] = (20, 70, 140)
                return cv2.addWeighted(frame, 0.7, tint, 0.3, 0)
            if self.filter_type == "edge":
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                return cv2.cvtColor(cv2.Canny(gray, 100, 200), cv2.COLOR_GRAY2BGR)
        except Exception:
            return frame
        return frame

    def capture_frame(self) -> Any | None:
        """Read and filter one frame, resized to a compact preview size."""
        if cv2 is None or self.cap is None or not self.cap.isOpened():
            return None
        ok, frame = self.cap.read()
        if not ok or frame is None:
            return None
        try:
            frame = cv2.resize(frame, (640, 480))
        except Exception:
            pass
        return self._apply_filter(frame)

    def save_snapshot(self, index: int = 0, filter_type: str | None = None,
                      name: str = "camera_snapshot.jpg") -> str:
        """Save one frame under ``logs/`` and return the path."""
        if cv2 is None:
            return "Snapshot unavailable: opencv-python is not installed."
        if self.cap is None or not self.cap.isOpened():
            if not self.open_camera(index, filter_type):
                return f"Snapshot failed: no camera at index {index}."
        frame = self.capture_frame()
        if frame is None:
            return f"Snapshot failed: camera {index} returned no frame."
        out_dir = self.base_path / "logs"
        out_dir.mkdir(parents=True, exist_ok=True)
        safe_name = "".join(character for character in name
                            if character.isalnum() or character in "-_.") or "camera_snapshot.jpg"
        target = out_dir / safe_name
        if not cv2.imwrite(str(target), frame):
            return f"Snapshot failed: could not write {target}."
        return f"Snapshot saved: {target}"

    # — streaming -----------------------------------------------------------
    def start_stream(self, index: int = 0, fullscreen: bool = False,
                     minimize: bool = False, filter_type: str | None = None,
                     max_frames: int | None = None, fps: int = 30,
                     on_frame: Callable[[Any], None] | None = None) -> str:
        """Run a bounded camera stream. ``stop_stream`` ends an unbounded one."""
        if not self.open_camera(index, filter_type):
            return f"Failed to open camera {index}."
        self.fullscreen = bool(fullscreen)
        self.minimize = bool(minimize)
        self.on_frame = on_frame
        self._running = True
        self._frame_count = 0
        started = time.monotonic()
        try:
            while self._running and self.cap is not None and self.cap.isOpened():
                frame = self.capture_frame()
                if frame is not None:
                    self._frame_count += 1
                    if self.on_frame is not None:
                        self.on_frame(frame)
                if max_frames is not None and self._frame_count >= int(max_frames):
                    break
                time.sleep(max(0.01, 1.0 / max(1, int(fps))))
        finally:
            self._running = False
            self.close()
        seconds = time.monotonic() - started
        return (f"Camera stream finished. Captured {self._frame_count} frames "
                f"in {seconds:.1f}s.")

    def stop_stream(self) -> bool:
        """Ask a running stream to stop; returns whether one was active."""
        was_running = self._running
        self._running = False
        return was_running

    def toggle_fullscreen(self, state: bool | None = None) -> bool:
        """Toggle (or explicitly set) fullscreen mode."""
        self.fullscreen = (not self.fullscreen) if state is None else bool(state)
        return self.fullscreen

    def set_minimize(self, state: bool) -> None:
        self.minimize = bool(state)

    def status(self) -> dict[str, Any]:
        return {
            "opencv": cv2 is not None,
            "camera_index": self.camera_index,
            "opened": bool(self.cap is not None and self.cap.isOpened()),
            "streaming": self._running,
            "frames": self._frame_count,
            "filter": self.filter_type,
            "fullscreen": self.fullscreen,
            "minimize": self.minimize,
        }


def map_preview_controller(base_path: str | Path | None = None) -> CameraMapController:
    """Create a controller and open the first camera that responds."""
    controller = CameraMapController(base_path)
    cameras = controller.detect_cameras()
    if cameras:
        controller.open_camera(cameras[0]["index"])
    return controller


_CONTROLLER: CameraMapController | None = None


def _controller() -> CameraMapController:
    global _CONTROLLER
    if _CONTROLLER is None:
        _CONTROLLER = CameraMapController()
    return _CONTROLLER


def camera_map_controller(parameters: dict | None = None, player: Any = None) -> str:
    """File-backed action handler. Never touches a Qt widget directly."""
    params = dict(parameters or {})
    action = str(params.get("action") or params.get("mode") or "status").strip().lower()
    controller = _controller()
    try:
        if action in {"detect", "list", "scan"}:
            cameras = controller.detect_cameras(
                max_index=int(params.get("max_index", 6))
            )
            if not cameras:
                return "No local camera detected. Check device permissions."
            rows = "; ".join(
                f"{camera['index']} {camera['backend']} "
                f"{camera['width']}x{camera['height']}@{camera['fps']}fps"
                for camera in cameras
            )
            return f"Detected {len(cameras)} camera(s): {rows}."

        if action in {"status"}:
            state = controller.status()
            return ("Camera status: "
                    f"opencv={'yes' if state['opencv'] else 'no'}, "
                    f"index={state['camera_index']}, opened={state['opened']}, "
                    f"streaming={state['streaming']}, frames={state['frames']}, "
                    f"filter={state['filter']}, "
                    f"fullscreen={state['fullscreen']}, minimize={state['minimize']}.")

        if action in {"start", "open", "stream"}:
            try:
                index = int(params.get("index", params.get("camera_index", 0)))
            except (TypeError, ValueError):
                index = 0
            name = str(params.get("filter_type") or params.get("filter")
                       or controller.filter_type)
            controller.apply_filter(name)
            fullscreen = bool(params.get("fullscreen", False))
            minimize = bool(params.get("minimize", False))
            if player is not None and hasattr(player, "start_camera_by_index"):
                player.start_camera_by_index(index, fullscreen, minimize)
                if hasattr(player, "set_camera_filter"):
                    player.set_camera_filter(name)
                return (f"Camera {index} starting with filter {name} "
                        f"({'fullscreen' if fullscreen else 'background' if minimize else 'normal'}).")
            frames = params.get("max_frames")
            return controller.start_stream(
                index, fullscreen, minimize, name,
                max_frames=int(frames) if frames is not None else 1,
            )

        if action in {"stop", "close"}:
            controller.stop_stream()
            if player is not None and hasattr(player, "stop_camera_stream"):
                player.stop_camera_stream()
            return "Camera stream stopped."

        if action in {"filter"}:
            name = str(params.get("filter_type") or params.get("filter") or "none")
            if not controller.apply_filter(name):
                return f"Unknown camera filter '{name}'. Use: {', '.join(FILTERS)}."
            if player is not None and hasattr(player, "set_camera_filter"):
                player.set_camera_filter(name)
            return f"Camera filter set to {name}."

        if action in {"fullscreen"}:
            requested = params.get("state")
            state = None if requested is None else str(requested).strip().lower() in {
                "1", "true", "yes", "on", "enable"
            }
            enabled = controller.toggle_fullscreen(state)
            return f"Camera fullscreen {'on' if enabled else 'off'}."

        if action in {"snapshot", "frame"}:
            try:
                index = int(params.get("index", 0))
            except (TypeError, ValueError):
                index = 0
            return controller.save_snapshot(index, controller.filter_type,
                                            str(params.get("name") or "camera_snapshot.jpg"))

        return ("Unknown camera action. Use: detect, status, start, stop, "
                "filter, fullscreen, snapshot.")
    except Exception as exc:
        return f"Camera controller failed: {exc}"


TOOL = {
    "name": "camera_map_controller",
    "description": (
        "Control Bob's local cameras and map preview: detect all cameras, "
        "show status, start/stop a stream, apply a video filter, toggle "
        "fullscreen or save a snapshot."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "detect | status | start | stop | filter | fullscreen | snapshot",
            },
            "index": {"type": "INTEGER", "description": "Local camera index (default 0)."},
            "filter_type": {
                "type": "STRING",
                "description": "none | enhance | grayscale | high_contrast | sepia | edge",
            },
            "fullscreen": {"type": "BOOLEAN", "description": "Start in fullscreen mode."},
            "minimize": {"type": "BOOLEAN", "description": "Start as background preview."},
            "max_frames": {"type": "INTEGER", "description": "Bounded frame count for headless use."},
            "name": {"type": "STRING", "description": "Snapshot file name."},
        },
        "required": ["action"],
    },
    "handler": camera_map_controller,
}


if __name__ == "__main__":
    print(camera_map_controller({"action": "detect"}))
    print(camera_map_controller({"action": "status"}))
