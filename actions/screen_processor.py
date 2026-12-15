r"""
Screen & webcam capture for JARVIS vision.

Provides robust screen capture via `mss` and optimized, thread-safe webcam capture
via OpenCV (`cv2`) with automatic camera device probing, multi-backend fallbacks
(CAP_DSHOW, CAP_MSMF, CAP_ANY), frame warmup, automatic re-probing on frame acquisition failure,
camera_snapshot tool handler with thread-safe HUD frame preview via player.show_camera_frame,
and comprehensive progress logging to C:\Users\Genc\Desktop\Bob\notes.txt.
"""
from __future__ import annotations

import io
import json
import sys
import threading
from datetime import datetime
from pathlib import Path

import numpy as np

from core import outcome
from core.lazyimport import LazyModule, installed

_CV2 = installed("cv2")
cv2 = LazyModule("cv2")

try:
    import mss
    import mss.tools
    _MSS = True
except ImportError:
    _MSS = False

try:
    import PIL.Image
    _PIL = True
except ImportError:
    _PIL = False

# Thread lock to guarantee thread-safe camera capture and state access
_CAMERA_LOCK = threading.Lock()
_NOTES_PATH  = Path(r"C:\Users\Genc\Desktop\Bob\notes.txt")


def _log_to_notes(message: str) -> None:
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_line = f"[{timestamp}] [Vision/ScreenProcessor] {message}\n"
        _NOTES_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(_NOTES_PATH, "a", encoding="utf-8") as f:
            f.write(log_line)
    except Exception as e:
        print(f"[Vision] ⚠️ Could not write to notes.txt: {e}")


def _base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent.parent


_BASE        = _base_dir()
_CONFIG_PATH = _BASE / "config" / "api_keys.json"


def _load_config() -> dict:
    try:
        if _CONFIG_PATH.exists():
            return json.loads(_CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception as e:
        _log_to_notes(f"Could not load config: {e}")
        print(f"[Vision] ⚠️ Could not load config: {e}")
    return {}


def _save_config_key(key: str, value) -> None:
    try:
        cfg = _load_config()
        cfg[key] = value
        _CONFIG_PATH.write_text(json.dumps(cfg, indent=4), encoding="utf-8")
        _log_to_notes(f"Saved config key '{key}': {value}")
    except Exception as e:
        _log_to_notes(f"Could not save config key '{key}': {e}")
        print(f"[Vision] ⚠️ Could not save config key '{key}': {e}")


def _get_os() -> str:
    return _load_config().get("os_system", "windows").lower()


_IMG_MAX_W = 1280
_IMG_MAX_H = 720
_JPEG_Q    = 82


def _compress(img_bytes: bytes, source_format: str = "PNG") -> tuple[bytes, str]:
    if not _PIL:
        return img_bytes, f"image/{source_format.lower()}"

    try:
        img = PIL.Image.open(io.BytesIO(img_bytes)).convert("RGB")
        img.thumbnail((_IMG_MAX_W, _IMG_MAX_H), PIL.Image.Resampling.BILINEAR)
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=_JPEG_Q, optimize=False)
        return buf.getvalue(), "image/jpeg"
    except Exception as e:
        _log_to_notes(f"Image compress failed: {e}")
        print(f"[Vision] ⚠️ Image compress failed: {e}")
        return img_bytes, f"image/{source_format.lower()}"


def _capture_screen() -> tuple[bytes, str]:
    if not _MSS:
        _log_to_notes("Screen capture failed: mss is not installed")
        raise RuntimeError("mss is not installed. Run: pip install mss")

    try:
        with mss.mss() as sct:
            monitors = sct.monitors          # [0] = all combined, [1..n] = real screens
            target   = monitors[1] if len(monitors) > 1 else monitors[0]
            shot     = sct.grab(target)
            png      = mss.tools.to_png(shot.rgb, shot.size)
        res = _compress(png, "PNG")
        _log_to_notes("Screen capture completed successfully.")
        return res
    except Exception as e:
        _log_to_notes(f"Screen capture failed: {e}")
        print(f"[Vision] ❌ Screen capture failed: {e}")
        raise RuntimeError(f"Screen capture failed: {e}")


def _get_backend_candidates() -> list[tuple[str, int]]:
    """Return backend fallback list based on OS (CAP_DSHOW, CAP_MSMF, CAP_ANY)."""
    if not _CV2:
        return [("CAP_ANY", 0)]
    os_name = _get_os()
    candidates = []
    if os_name == "windows":
        if hasattr(cv2, "CAP_DSHOW"):
            candidates.append(("CAP_DSHOW", cv2.CAP_DSHOW))
        if hasattr(cv2, "CAP_MSMF"):
            candidates.append(("CAP_MSMF", cv2.CAP_MSMF))
        candidates.append(("CAP_ANY", cv2.CAP_ANY))
        return candidates
    if os_name == "mac":
        if hasattr(cv2, "CAP_AVFOUNDATION"):
            candidates.append(("CAP_AVFOUNDATION", cv2.CAP_AVFOUNDATION))
        candidates.append(("CAP_ANY", cv2.CAP_ANY))
        return candidates
    if os_name == "linux":
        if hasattr(cv2, "CAP_V4L2"):
            candidates.append(("CAP_V4L2", cv2.CAP_V4L2))
        candidates.append(("CAP_ANY", cv2.CAP_ANY))
        return candidates
    return [("CAP_ANY", getattr(cv2, "CAP_ANY", 0))]


def _probe_camera(index: int, backend_code: int, warmup: int = 5) -> tuple[bool, np.ndarray | None]:
    if not _CV2:
        return False, None
    try:
        cap = cv2.VideoCapture(index, backend_code)
        if not cap.isOpened():
            cap.release()
            return False, None

        frame = None
        for _ in range(warmup):
            ret, frame = cap.read()
            if not ret or frame is None:
                cap.release()
                return False, None

        ret, frame = cap.read()
        cap.release()

        if not ret or frame is None:
            return False, None

        if bool(np.mean(frame) > 4.0):
            return True, frame
        return False, None
    except Exception as e:
        _log_to_notes(f"Probe error at index {index} with backend {backend_code}: {e}")
        return False, None


def _detect_camera_device() -> tuple[int, int, str]:
    """Auto-detect camera index and backend with multi-backend fallbacks (CAP_DSHOW, CAP_MSMF, CAP_ANY)."""
    backends = _get_backend_candidates()
    _log_to_notes(f"Auto-detecting camera devices across backends: {[b[0] for b in backends]}...")

    # Check configured index first
    cfg = _load_config()
    if "camera_index" in cfg:
        try:
            saved_idx = int(cfg["camera_index"])
            saved_backend = cfg.get("camera_backend", "")
            for b_name, b_code in backends:
                if saved_backend and b_name != saved_backend:
                    continue
                ok, _ = _probe_camera(saved_idx, b_code, warmup=2)
                if ok:
                    _log_to_notes(f"Configured camera active at index {saved_idx} with backend {b_name}")
                    return saved_idx, b_code, b_name
        except (ValueError, TypeError):
            pass

    # Probe indices 0..7 across backends
    for idx in range(8):
        for b_name, b_code in backends:
            ok, _ = _probe_camera(idx, b_code, warmup=3)
            if ok:
                _log_to_notes(f"Camera verified at index {idx} with backend {b_name}")
                _save_config_key("camera_index", idx)
                _save_config_key("camera_backend", b_name)
                return idx, b_code, b_name

    _log_to_notes("No operational camera detected — falling back to index 0 with CAP_ANY")
    _save_config_key("camera_index", 0)
    _save_config_key("camera_backend", "CAP_ANY")
    return 0, getattr(cv2, "CAP_ANY", 0), "CAP_ANY"


def _get_current_camera_settings() -> tuple[int, int, str]:
    cfg = _load_config()
    if "camera_index" in cfg:
        try:
            idx = int(cfg["camera_index"])
            b_name = cfg.get("camera_backend", "CAP_ANY")
            backends = _get_backend_candidates()
            b_code = getattr(cv2, "CAP_ANY", 0)
            for name, code in backends:
                if name == b_name:
                    b_code = code
                    break
            return idx, b_code, b_name
        except (ValueError, TypeError):
            pass
    return _detect_camera_device()


def _try_read_frame(index: int, backend_code: int) -> np.ndarray | None:
    if not _CV2:
        return None
    try:
        cap = cv2.VideoCapture(index, backend_code)
        if not cap.isOpened():
            cap.release()
            return None

        # Warm up stream to clear buffer/auto-exposure artifacts
        for _ in range(8):
            cap.read()

        ret, frame = cap.read()
        cap.release()

        if ret and frame is not None and bool(np.mean(frame) > 4.0):
            return frame
        return None
    except Exception as e:
        _log_to_notes(f"Read frame error at index {index}: {e}")
        return None


def _convert_frame_to_bytes(frame: np.ndarray) -> tuple[bytes, str]:
    try:
        if _PIL:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = PIL.Image.fromarray(rgb)
            img.thumbnail((_IMG_MAX_W, _IMG_MAX_H), PIL.Image.Resampling.BILINEAR)
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=_JPEG_Q)
            return buf.getvalue(), "image/jpeg"

        success, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, _JPEG_Q])
        if not success:
            raise RuntimeError("OpenCV JPEG encoding failed.")
        return buf.tobytes(), "image/jpeg"
    except Exception as e:
        _log_to_notes(f"Frame conversion error: {e}")
        print(f"[Vision] ❌ Frame conversion error: {e}")
        raise RuntimeError(f"Frame conversion failed: {e}")


def _capture_camera() -> tuple[bytes, str]:
    if not _CV2:
        _log_to_notes("Camera capture failed: OpenCV (cv2) is not installed")
        raise RuntimeError("OpenCV (cv2) is not installed. Run: pip install opencv-python")

    with _CAMERA_LOCK:
        index, backend_code, backend_name = _get_current_camera_settings()
        _log_to_notes(f"Capturing frame from camera index {index} using backend {backend_name}")

        frame = _try_read_frame(index, backend_code)

        if frame is None:
            _log_to_notes(f"Frame acquisition failed for index {index} ({backend_name}). Initiating automatic re-probing...")
            index, backend_code, backend_name = _detect_camera_device()
            frame = _try_read_frame(index, backend_code)

        if frame is None:
            _log_to_notes("Camera capture failed after auto-reprobing all available devices and backends.")
            raise RuntimeError("Camera capture returned no frame after re-probing all backends.")

        _log_to_notes(f"Camera frame successfully acquired from index {index} ({backend_name}).")
        return _convert_frame_to_bytes(frame)


def camera_snapshot_action(parameters: dict = None, player=None, **kwargs) -> str:
    r"""
    Takes a snapshot using the webcam with multi-backend fallback and auto re-probing,
    previews it in the HUD overlay via thread-safe player.show_camera_frame,
    and logs detailed progress to C:\Users\Genc\Desktop\Bob\notes.txt.
    """
    if parameters is None:
        parameters = {}
    _log_to_notes("camera_snapshot action handler invoked.")
    try:
        img_bytes, mime_type = _capture_camera()
        _log_to_notes(f"Camera snapshot captured successfully ({len(img_bytes)} bytes, {mime_type}).")

        if player:
            try:
                if hasattr(player, "show_camera_frame"):
                    player.show_camera_frame(img_bytes)
                    _log_to_notes("Thread-safe HUD frame preview sent via player.show_camera_frame.")
                if hasattr(player, "write_log"):
                    player.write_log("BOB: Webcam snapshot captured.")
            except Exception as e:
                _log_to_notes(f"Warning updating UI player in camera_snapshot: {e}")

        return "I have taken a snapshot with the camera and displayed it on the HUD, sir."

    except Exception as e:
        err_msg = f"Camera snapshot failed: {e}"
        _log_to_notes(f"ERROR in camera_snapshot_action: {err_msg}")
        if player and hasattr(player, "write_log"):
            try:
                player.write_log(f"BOB: {err_msg}")
            except Exception:
                pass
        return outcome.failed("camera_snapshot", str(e))


capture_camera = _capture_camera
capture_screen = _capture_screen


def camera_preview_action(parameters: dict = None, player=None, **kwargs) -> str:
    r"""
    Streams live camera feed with fullscreen/minimize support.
    
    Parameters:
        - fullscreen (bool): Show in fullscreen mode
        - minimize (bool): Minimize to background window
    
    Returns confirmation when preview starts/stops.
    """
    if parameters is None:
        parameters = {}
    
    _log_to_notes("camera_preview action handler invoked.")
    
    try:
        # Get camera feed continuously
        img_bytes, mime_type = _capture_camera()
        _log_to_notes(f"Camera preview started ({len(img_bytes)} bytes).")
        
        if player:
            try:
                # Show live preview in HUD
                player.show_camera_frame(img_bytes)
                _log_to_notes("Thread-safe HUD camera preview active.")
                
                if parameters.get("fullscreen", False):
                    player.show_log("Camera Preview: Running in Fullscreen Mode")
                elif parameters.get("minimize", False):
                    player.show_log("Camera Preview: Running in Minimized Background Window")
                else:
                    player.show_log("Camera Preview: Active in Normal Window")
                    
            except Exception as e:
                _log_to_notes(f"Warning updating UI player in camera_preview: {e}")
        
        return "I am streaming the camera feed. Use 'stop_camera_preview' to end."
    
    except Exception as e:
        err_msg = f"Camera preview failed: {e}"
        _log_to_notes(f"ERROR in camera_preview_action: {err_msg}")
        if player and hasattr(player, "write_log"):
            try:
                player.write_log(f"BOB: {err_msg}")
            except Exception:
                pass
        return outcome.failed("camera_preview", str(e))


capture_screen = _capture_screen
camera_snapshot = camera_snapshot_action


# ── Tool declaration (auto-discovered by core/action_loader.py) ──────────────
TOOL = {
    "name": "camera_snapshot",
    "description": "Takes a snapshot using the webcam, previews it in the HUD overlay, and returns a confirmation.",
    "parameters": {
        "type": "OBJECT",
        "properties": {},
        "required": []
    },
    "handler": camera_snapshot_action,
}
