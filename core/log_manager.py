import asyncio
import datetime
import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, TextIO

# Ensure the base directory is accessible even if script is run from elsewhere
BASE_DIR = Path(__file__).resolve().parent.parent
LOG_FILE_PATH = BASE_DIR / "logs" / "system.log"

# Create logs directory if it does not exist
LOGS_DIR = BASE_DIR / "logs"
if not LOGS_DIR.exists():
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

# Set up default logging configuration for the system
DEFAULT_LOG_LEVEL = logging.INFO
LOG_FORMAT = "%(asctime)s - %(levelname)s - [%(name)s] - %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


class _SystemLogger:
    """Internal logger wrapper that ensures all critical logs are persisted to disk."""

    def __init__(self, level: int = logging.INFO):
        self.logger = logging.getLogger("system")
        if not self.logger.handlers:
            # Create file handler
            fh = logging.FileHandler(LOG_FILE_PATH)
            fh.setLevel(logging.DEBUG)
            fh.setFormatter(logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT))

            # Create console handler for immediate feedback (optional, can be disabled in strict silent mode)
            ch = logging.StreamHandler()
            ch.setLevel(level)
            ch.setFormatter(logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT))

            # Add handlers to the root logger of this subsystem
            self.logger.addHandler(fh)
            self.logger.addHandler(ch)
            self.logger.setLevel(DEFAULT_LOG_LEVEL)

    def log(self, level: int, message: str, exc_info: Optional[Any] = None):
        if exc_info:
            self.logger.exception(message, exc_info=exc_info)
        else:
            self.logger.log(level, message)

    def debug(self, msg: str):
        self.log(logging.DEBUG, msg)

    def info(self, msg: str):
        self.log(logging.INFO, msg)

    def warning(self, msg: str):
        self.log(logging.WARNING, msg)

    def error(self, msg: str):
        self.log(logging.ERROR, msg)

    def critical(self, msg: str):
        self.log(logging.CRITICAL, msg)


class LogManager:
    """Central manager for logging operations including session history and memory updates."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.logger = _SystemLogger()
            cls._instance.session_history_path = BASE_DIR / "memory" / "session_history.jsonl"
            cls._instance.long_term_memory_path = BASE_DIR / "memory" / "long_term.json"
            cls._instance.status_log_path = LOG_FILE_PATH
        return cls._instance

    def initialize_session(self, session_id: str) -> None:
        """Initializes or updates the active session entry in long-term memory and history."""
        try:
            # Update long term memory with session start
            self._update_long_term_memory({
                "sessions": {session_id: f"Started at {datetime.datetime.now()}"}
            })

            # Initialize session history file if it doesn't exist
            if not self.session_history_path.exists():
                with open(self.session_history_path, 'w', encoding='utf-8') as f:
                    f.write(f"{session_id}\n")
        except Exception as e:
            self.logger.error(f"Failed to initialize session {session_id}: {e}", exc_info=e)

    def log_event(self, event_type: str, details: Dict[str, Any]) -> None:
        """Logs a specific system event to both the file history and console/logger."""
        timestamp = datetime.datetime.now().isoformat()
        event_data = f"{timestamp} | {event_type}: {json.dumps(details, default=str)}"

        self.logger.info(f"[SYSTEM] {event_data}")

        # Append to session history (append mode)
        try:
            with open(self.session_history_path, 'a', encoding='utf-8') as f:
                # Write timestamp and event type for easy parsing later
                f.write(f"{timestamp}|{event_type}|" + str(details) + "\n")
        except Exception as e:
            self.logger.error(f"Failed to append to session history: {e}", exc_info=e)

    def _update_long_term_memory(self, data: Dict[str, Any]) -> None:
        """Safely updates the long-term memory JSON file."""
        try:
            if not self.long_term_memory_path.exists():
                self.logger.info(f"Creating new long term memory at {self.long_term_memory_path}")
                with open(self.long_term_memory_path, 'w', encoding='utf-8') as f:
                    json.dump({"data": data}, f)
                return

            with open(self.long_term_memory_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if not content.strip():
                # Empty file or just whitespace, treat as new
                with open(self.long_term_memory_path, 'w', encoding='utf-8') as f:
                    json.dump({"data": data}, f)
                return

            current_data = json.loads(content)
            
            # Merge data carefully. If 'data' key exists, merge into it.
            if "data" in current_data:
                if isinstance(data, dict):
                    current_data["data"].update(data)
                else:
                    current_data["data"] = {
                        "last_update": datetime.datetime.now().isoformat(),
                        "content": data if isinstance(data, str) else str(data)
                    }
            elif not isinstance(current_data, dict):
                 current_data = {"data": data}

            with open(self.long_term_memory_path, 'w', encoding='utf-8') as f:
                json.dump(current_data, f, indent=2)

        except json.JSONDecodeError as e:
            self.logger.error(f"JSON decode error in long term memory update: {e}", exc_info=e)
            # Fallback: write raw data to prevent lock-in
            with open(self.long_term_memory_path, 'w', encoding='utf-8') as f:
                f.write(f"# JSON Corruption detected. Raw data written.\n{json.dumps(data)}")
        except Exception as e:
            self.logger.error(f"Unexpected error updating long term memory: {e}", exc_info=e)

    def flush_logs(self) -> None:
        """Force a flush of all buffered logs to ensure persistence before shutdown."""
        # Logging in Python writes directly to files when using FileHandler,
        # but calling info/error on the root logger or flushing handlers ensures buffers are cleared.
        for handler in self.logger.handlers:
            if hasattr(handler, 'flush'):
                handler.flush()

    def get_last_errors(self, count: int = 10) -> List[str]:
        """Reads and returns the last N error lines from the log file."""
        errors = []
        try:
            if not LOGS_DIR.exists():
                return errors
            with open(LOG_FILE_PATH, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            # Reverse to get latest first
            reversed_lines = list(reversed(lines))
            for line in reversed_lines[:count]:
                if "ERROR" in line or "CRITICAL" in line or "Exception" in line:
                    errors.append(line.strip())
        except Exception:
            pass
        return errors

    def cleanup_old_logs(self, age_days: int = 7) -> None:
        """Deletes log files older than specified days."""
        try:
            now = datetime.datetime.now()
            cutoff = now - datetime.timedelta(days=age_days)
            
            # Only if LOGS_DIR exists
            if not LOGS_DIR.exists():
                return

            for file_path in LOGS_DIR.iterdir():
                if file_path.suffix == '.log':
                    file_mtime = datetime.datetime.fromtimestamp(file_path.stat().st_mtime)
                    if file_mtime < cutoff:
                        try:
                            file_path.unlink()
                            self.logger.debug(f"Deleted old log file: {file_path}")
                        except Exception as e:
                            self.logger.error(f"Failed to delete {file_path}: {e}", exc_info=e)
        except Exception as e:
            self.logger.error(f"Error during log cleanup: {e}", exc_info=e)


# Singleton instance to be used globally
system_logger = LogManager()
