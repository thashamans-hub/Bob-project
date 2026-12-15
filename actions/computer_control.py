import time
from datetime import datetime
from pathlib import Path
import threading
from typing import Dict, Any, Optional
import logging

try:
    import pyautogui
except Exception:
    pyautogui = None
try:
    import cv2
except Exception:
    cv2 = None
try:
    import numpy as np
except Exception:
    np = None

logger = logging.getLogger(__name__)

class ComputerControl:
    def __init__(self):
        self.logger = logger
        self._camera_thread: Optional[threading.Thread] = None
        self._camera_running = False
        self._capture_callback = None
        self._camera_frame_queue = []

    def _action_drag(self, args: Dict[str, Any]) -> Dict[str, Any]:
        x_start, y_start = args.get("x1"), args.get("y1")
        x_end, y_end = args.get("x2"), args.get("y2")
        
        if not all([x_start, y_start, x_end, y_end]):
            return {"action": "drag", "status": "unverified", "message": "Missing coordinates."}
            
        try:
            pyautogui.dragTo(x_end, y_end, duration=0.5)
            time.sleep(0.2)
            return {"action": "drag", "x1": x_start, "y1": y_start, "x2": x_end, "y2": y_end, "status": "done"}
        except Exception as e:
            self.logger.error(f"Drag action failed: {e}")
            return {"action": "drag", "x1": x_start, "y1": y_start, "x2": x_end, "y2": y_end, "status": "error", "message": str(e)}

    def _action_move(self, args: Dict[str, Any]) -> Dict[str, Any]:
        x = args.get("x")
        y = args.get("y")
        
        if not all([x, y]):
            return {"action": "move", "status": "unverified", "message": "Missing coordinates."}
            
        try:
            pyautogui.moveTo(x, y)
            time.sleep(0.1)
            return {"action": "move", "x": x, "y": y, "status": "done"}
        except Exception as e:
            self.logger.error(f"Move action failed: {e}")
            return {"action": "move", "x": x, "y": y, "status": "error", "message": str(e)}

    def _action_press(self, args: Dict[str, Any]) -> Dict[str, Any]:
        key = args.get("key")
        hold_time = float(args.get("duration", 0))
        
        if not key:
            return {"action": "press", "status": "unverified", "message": "Missing key argument."}
            
        try:
            if hold_time > 0:
                pyautogui.keyDown(key)
                time.sleep(hold_time)
                pyautogui.keyUp(key)
            else:
                pyautogui.press(key)
            time.sleep(0.1)
            return {"action": "press", "key": key, "duration": hold_time, "status": "done"}
        except Exception as e:
            self.logger.error(f"Press action failed: {e}")
            return {"action": "press", "key": key, "duration": hold_time, "status": "error", "message": str(e)}

    def _action_screenshot(self, args: Dict[str, Any]) -> Dict[str, Any]:
        region = args.get("region")
        file_path = args.get("file_path", f"Screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
        
        try:
            if region:
                img = pyautogui.screenshot(region=region)
            else:
                img = pyautogui.screenshot()
            
            save_path = Path(file_path)
            save_path.parent.mkdir(parents=True, exist_ok=True)
            img.save(str(save_path))
            
            return {"action": "screenshot", "file_path": str(save_path), "status": "done"}
        except Exception as e:
            self.logger.error(f"Screenshot action failed: {e}")
            return {"action": "screenshot", "file_path": file_path, "status": "error", "message": str(e)}

    def _action_type(self, args: Dict[str, Any]) -> Dict[str, Any]:
        text = args.get("text", "")
        
        if not text:
            return {"action": "type", "status": "unverified", "message": "Missing text argument."}
            
        try:
            pyautogui.write(text, interval=0.1)
            time.sleep(0.2)
            return {"action": "type", "text": text, "status": "done"}
        except Exception as e:
            self.logger.error(f"Type action failed: {e}")
            return {"action": "type", "text": text, "status": "error", "message": str(e)}

    def _action_camera(self, args: Dict[str, Any], player: Optional[Any] = None) -> Dict[str, Any]:
        action_type = args.get("stream", "snapshot")
        camera_index = int(args.get("camera_index", 0))
        fullscreen = args.get("fullscreen", False)
        minimize = args.get("minimize", False)
        
        try:
            # Try multiple camera backends for better compatibility
            cap = None
            backends = [
                cv2.VideoCapture(camera_index, cv2.CAP_DSHOW),  # Windows DirectShow (best for webcams)
                cv2.VideoCapture(camera_index, cv2.CAP_MSMF),  # Media Foundation (Windows 10+)
                cv2.VideoCapture(camera_index, cv2.CAP_ANY),   # Try all backends
                cv2.VideoCapture(camera_index),                 # Auto-detect
            ]
            
            cap = None
            for backend in backends:
                if backend.isOpened():
                    cap = backend
                    break
            
            if not cap or not cap.isOpened():
                return {"action": "camera", "status": "error", "message": f"Could not open camera index {camera_index}."}
            
            ret, frame = cap.read()
            cap.release()
            
            if not ret:
                return {"action": "camera", "status": "error", "message": "Failed to capture frame from webcam."}

            success, encoded_image = cv2.imencode('.jpg', frame)
            if not success:
                return {"action": "camera", "status": "error", "message": "Failed to encode frame."}

            img_bytes = encoded_image.tobytes()
            
            # Update player UI with camera state
            if player and hasattr(player, "show_camera_frame"):
                player.show_camera_frame(img_bytes)
                
            if fullscreen:
                if player and hasattr(player, "write_log"):
                    player.write_log("Camera Preview: Running in Fullscreen Mode")
            elif minimize:
                if player and hasattr(player, "write_log"):
                    player.write_log("Camera Preview: Running in Minimized Background Window")
            
            return {"action": "camera", "status": "done", "camera_index": camera_index}
        except ImportError as ie:
            return {"action": "camera", "status": "error", "message": f"OpenCV import failed: {ie}"}
        except Exception as e:
            error_msg = str(e)
            if player and hasattr(player, "write_log"):
                player.write_log(f"Camera Error: {error_msg}")
            return {"action": "camera", "status": "error", "message": error_msg}

    def execute_action(self, action_name: str, args: Dict[str, Any], player: Optional[Any] = None) -> Dict[str, Any]:
        action_methods = {
            "drag": self._action_drag,
            "move": self._action_move,
            "press": self._action_press,
            "screenshot": self._action_screenshot,
            "type": self._action_type,
            "camera": lambda a: self._action_camera(a, player),
        }

        if action_name not in action_methods:
            return {"status": "error", "message": f"Unknown action: {action_name}"}
        if action_name in {"drag", "move", "press", "screenshot", "type"} and pyautogui is None:
            return {"status": "error", "message": "pyautogui is not available."}
        if action_name == "camera" and cv2 is None:
            return {"status": "error", "message": "cv2 (opencv-python) is not available."}

        method = action_methods[action_name]
        return method(args)


def computer_control_action(parameters: dict, player=None, session_memory=None) -> str:
    action_name = parameters.get("action", "").strip().lower()
    ctrl = ComputerControl()
    result = ctrl.execute_action(action_name, parameters, player=player)
    if result.get("status") == "error":
        return f"Sir, computer control action '{action_name}' failed: {result.get('message', 'unknown error')}."
    return f"Computer control action '{action_name}' executed successfully, sir."


TOOL = {
    "name": "computer_control",
    "description": (
        "Performs computer control actions such as moving the mouse, dragging, "
        "pressing keys, typing text, taking screenshots, and capturing camera frames."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "Action to perform: 'drag', 'move', 'press', 'screenshot', 'type', or 'camera'.",
                "enum": ["drag", "move", "press", "screenshot", "type", "camera"]
            },
            "x": {"type": "NUMBER"},
            "y": {"type": "NUMBER"},
            "x1": {"type": "NUMBER"},
            "y1": {"type": "NUMBER"},
            "x2": {"type": "NUMBER"},
            "y2": {"type": "NUMBER"},
            "key": {"type": "STRING"},
            "duration": {"type": "NUMBER"},
            "text": {"type": "STRING"},
            "file_path": {"type": "STRING"}
        },
        "required": ["action"]
    },
    "handler": computer_control_action,
}
