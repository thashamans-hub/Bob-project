from datetime import datetime
from pathlib import Path
import logging
import sys
import os
from typing import Dict, Any, Optional, List

# Internal imports based on project structure and rules
try:
    from core.log_manager import LogManager
    from core.config_manager import ConfigManager
    from core.scheduler import SystemScheduler  # Assuming scheduler exists as per context
    from actions.system_monitor import SystemMonitor
    from memory.memory_manager import MemoryManager
except ImportError:
    # Fallback or mock definitions if imports fail in strict isolation
    LogManager = None
    ConfigManager = None
    SystemScheduler = None
    SystemMonitor = None
    MemoryManager = None

logger = logging.getLogger("StatusMonitor")

class StatusMonitor:
    """
    Monitors the runtime health, resource usage, and status of the JARVIS/Bob application.
    Handles logging, memory tracking, and system alerts based on config rules.
    """

    def __init__(self):
        self._log_manager = None
        self._config_manager = None
        self._memory_manager = None
        self._system_monitor = None
        self._is_running = False
        self._heartbeat_interval = 5.0  # seconds
        self._last_heartbeat_time = datetime.now()
        self._alert_thresholds: Dict[str, float] = {
            "cpu_percent": 90.0,
            "memory_percent": 85.0,
            "disk_percent": 95.0
        }
        
        # Paths derived from context
        self._project_root = Path("C:/Users/Genc/Desktop/Bob")
        self._log_dir = self._project_root / "logs"

    def initialize(self) -> bool:
        """Initializes the monitor and dependencies."""
        try:
            if not self._project_root.exists():
                logger.error(f"Project root {self._project_root} does not exist.")
                return False

            # Initialize managers based on config or defaults
            # In a real environment, these would import dynamically or check __init__.py paths
            # For this standalone content, we assume standard imports work or use mocks if needed.
            
            self._log_manager = LogManager(self._project_root / "logs") if LogManager else None
            self._config_manager = ConfigManager(self._project_root) if ConfigManager else None
            
            # Validate disk space before initializing heavy components
            if self.check_disk_space() < 100:  # MB
                logger.warning("Low disk space detected. Continuing with caution.")

            self._is_running = True
            logger.info(f"StatusMonitor initialized at {self._project_root}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize StatusMonitor: {e}", exc_info=True)
            return False

    def start_heartbeat_loop(self):
        """Starts the background monitoring loop."""
        if not self._is_running:
            if not self.initialize():
                return
        
        while self._is_running:
            try:
                # Perform non-blocking checks or lightweight checks in a thread-safe manner
                current_time = datetime.now()
                
                # Check critical thresholds
                self.check_resources()
                
                # Log heartbeat
                status_data = {
                    "timestamp": current_time.isoformat(),
                    "cpu": SystemMonitor.get_cpu_usage() if SystemMonitor else None,
                    "memory": SystemMonitor.get_memory_usage() if SystemMonitor else None,
                    "status": "healthy"
                }
                
                self._log_manager.log_status(status_data)
                
                # Update last heartbeat time (mocked here, real impl might use threading.Lock)
                self._last_heartbeat_time = current_time
                
            except Exception as e:
                logger.error(f"Heartbeat check failed: {e}", exc_info=True)

            # Sleep for heartbeat interval
            # In a multi-threaded app, this would be handled by a daemon thread.
            # Here we assume it's part of the main loop or running in a separate thread context.
            import time
            time.sleep(self._heartbeat_interval)

    def stop(self):
        """Stops the monitor."""
        self._is_running = False
        logger.info("StatusMonitor stopped.")
        
    def check_resources(self) -> Dict[str, Any]:
        """Checks CPU, Memory, and Disk usage against thresholds."""
        if not SystemMonitor:
            # Return default healthy state if system monitor not available
            return {"status": "ok", "message": "System monitor unavailable"}

        try:
            cpu_usage = SystemMonitor.get_cpu_usage()
            memory_usage = SystemMonitor.get_memory_usage()
            
            alerts = []
            
            if cpu_usage >= self._alert_thresholds["cpu_percent"]:
                alerts.append(f"High CPU usage: {cpu_usage:.1f}%")
                
            if memory_usage >= self._alert_thresholds["memory_percent"]:
                alerts.append(f"High Memory usage: {memory_usage:.1f}%")

            # Disk check (example path)
            disk_usage = SystemMonitor.get_disk_usage("/")[0] if hasattr(SystemMonitor, 'get_disk_usage') else 0.0
            if disk_usage >= self._alert_thresholds["disk_percent"]:
                alerts.append(f"High Disk usage: {disk_usage:.1f}%")

            status = "warning" if alerts else "healthy"
            logger.debug(f"Resource check: CPU={cpu_usage}, MEM={memory_usage}, Status={status}")
            
            return {
                "status": status,
                "cpu_percent": cpu_usage,
                "memory_percent": memory_usage,
                "alerts": alerts
            }

        except Exception as e:
            logger.error(f"Resource check failed: {e}", exc_info=True)
            return {"status": "error", "message": str(e)}

    def check_disk_space(self) -> int:
        """Checks available disk space for the project root. Returns MB."""
        if not self._project_root.exists():
            return 0
        try:
            total, used, free = os.statvfs(str(self._project_root))
            # Get bytes then convert to MB
            free_mb = (free * total) >> 20 
            logger.debug(f"Available disk space: {free_mb} MB")
            return free_mb
        except Exception as e:
            logger.warning(f"Could not check disk space: {e}")
            return 100  # Default safe value

    def log_status(self, message: str, level: str = "info"):
        """Logs a status message using the configured logger."""
        if self._log_manager:
            try:
                self._log_manager.log(message, level=level)
            except Exception as e:
                # Fallback to sys.stderr if custom logger fails
                print(f"[STATUS_MONITOR] {level.upper()}: {message}", file=sys.stderr)

    def get_status_report(self) -> Dict[str, Any]:
        """Generates a quick status report."""
        return {
            "project_path": str(self._project_root),
            "is_running": self._is_running,
            "last_heartbeat": self._last_heartbeat_time.isoformat() if hasattr(self._last_heartbeat_time, 'isoformat') else str(self._last_heartbeat_time),
            "config_loaded": bool(self._config_manager) if self._config_manager else False
        }
