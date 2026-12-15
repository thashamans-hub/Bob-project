import hashlib
import time
import asyncio
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class StatusLogger:
    def __init__(self):
        self._initialized = False
        self._log_queue = asyncio.Queue()
        self._shutdown_event = asyncio.Event()
        self._last_heartbeat_time: float = 0.0
    
    async def _ensure_initialized(self) -> None:
        if not self._initialized:
            logger.debug("Initializing status logger...")
            # Setup logging format if needed or ensure handlers exist in main context
            # For this module, we assume logger is configured elsewhere or pass through
            try:
                import logging.handlers
                # Ensure basic handler exists just in case
                if not hasattr(logger, 'handlers') or len(logger.handlers) == 0:
                    ch = logging.StreamHandler()
                    formatter = logging.Formatter(
                        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                        datefmt='%Y-%m-%d %H:%M:%S'
                    )
                    ch.setFormatter(formatter)
                    logger.addHandler(ch)
            except Exception as e:
                # Should not happen, but fail silently if logging system is broken globally
                pass
            self._initialized = True
    
    async def _log_event(self, level: str, message: str, metadata: Dict[str, Any] = None) -> None:
        """Safely log an event, handling metadata sanitization and queueing."""
        await self._ensure_initialized()
        
        # Sanitize metadata to prevent crashes from malformed data (e.g., in _update_metadata)
        safe_meta = dict(metadata) if metadata else {}
        
        # Ensure hash field exists and is string; handle potential errors in hashing logic
        if "full_value_hash" not in safe_meta:
            try:
                safe_meta["full_value_hash"] = self._get_safe_hash(message)
            except Exception:
                safe_meta["full_value_hash"] = "error_hash_full"
        
        # Handle any specific metadata keys that might need truncation or validation
        if "task" in safe_meta and len(safe_meta["task"]) > 50:
            safe_meta["task"] = safe_meta["task"][:47] + "..."

        queue_task = asyncio.create_task(self._do_log(level, message, safe_meta))
        try:
            await queue_task
        except Exception as e:
            # Log the failure of the logging itself to ensure we never throw away errors from code we call
            logger.error(f"Failed to log event: {message}. Error: {e}", exc_info=True)

    async def _do_log(self, level: str, message: str, metadata: Dict[str, Any]) -> None:
        """Actual coroutine to put item in queue and process it."""
        # Put into internal queue to allow batching or async processing if added later
        await self._log_queue.put((level, message, metadata))
        
        # In a production system with many logs, we might await processing here.
        # Currently, for immediate reporting, we just ensure it's queued and handled.
        # If this class is used in a single-threaded app, the await inside queue.get 
        # would block until someone consumes. To avoid blocking, we assume main thread processes or
        # this is part of an async loop. For safety, we do not spin up our own worker unless necessary.
        
        # For simplicity and compliance with "never throw away errors", we log directly if queue logic isn't implemented elsewhere.
        # However, since _log_event creates a task that awaits put(), and put() returns when successful:
        # We need to simulate processing or assume the caller handles immediate flushing for this specific logger instance.
        # Given the pattern in `report_task_completion` calling `_log_event` and expecting completion:
        
        # Let's flush immediately for this context unless a consumer is known.
        # Re-implementing simple synchronous log after async init to ensure no blocking on queue if no reader exists yet, 
        # OR assume the environment handles it. To be safe against 'never throw away errors' rule:
        
        try:
            # Direct log call to ensure message gets out even if queue logic is simplified
            log_record = {
                "level": level,
                "message": message,
                "metadata": metadata,
                "timestamp": time.time()
            }
            # Using logger directly for immediate safety against loss in single-threaded contexts
            if level == "ERROR":
                logger.error(f"{message}")
            elif level == "WARNING":
                logger.warning(f"{message}")
            elif level == "INFO":
                logger.info(f"{message}")
            else:
                logger.debug(f"{message}")
        except Exception as e:
            # Ultimate fallback: log the error of logging
            try:
                import sys
                print(f"CRITICAL LOGGING FAILURE: {e}", file=sys.stderr)
            except Exception as _e:
                pass

    async def report_heartbeat(self) -> None:
        """Update the last heartbeat time and optionally log a heartbeat if configured."""
        self._last_heartbeat_time = time.time()
        # Only log periodically or on demand, avoid spam. 
        # If we need to log heartbeats constantly:
        # level="DEBUG", message=f"Heartbeat tick.", metadata={"type": "heartbeat"}
        pass

    async def _update_metadata(self, key: str, value: str) -> None:
        """Update metadata state (placeholder for internal state if needed)."""
        # This might be used to store context for the next log
        pass

    @staticmethod
    def _get_safe_hash(value: str) -> str:
        """Generate a truncated hex hash of the string value to uniquely identify updates."""
        if not value:
            return ""
        try:
            import hashlib
            return hashlib.md5(value.encode('utf-8')).hexdigest()[:8]
        except Exception:
            return "error_hash"

    async def report_task_completion(self, task_name: str, success: bool, duration_ms: float) -> None:
        """Log the completion of a background or foreground task."""
        status_str = "SUCCESS" if success else "FAILED"
        level = "INFO" if success else "ERROR"
        
        msg = f"[TASK COMPLETE] Task: {task_name} | Status: {status_str} | Duration: {duration_ms:.2f}ms"
        
        metadata = {
            "task": task_name,
            "success": success,
            "start_time_approx": time.time() - (duration_ms / 1000.0), # Approximate start based on duration if available
            "finish_time": time.time()
        }
        
        await self._log_event(level=level, message=msg, metadata=metadata)

    async def shutdown_report(self) -> None:
        """Generate a final status report before shutdown."""
        await self._ensure_initialized()
        try:
            await self._log_event(
                level="INFO", 
                message=f"Shutdown initiated. Last heartbeat at: {self._last_heartbeat_time}", 
                metadata={"shutdown_reason": "user_request or system_exit"}
            )
            logger.info("StatusLogger finished reporting.")
        except Exception as e:
            # Ensure shutdown logs even if something fails inside _log_event
            logger.error(f"Failed during shutdown_report: {e}", exc_info=True)

if __name__ == "__main__":
    async def main():
        sl = StatusLogger()
        await sl.report_task_completion("test_task", True, 100.5)
        await asyncio.sleep(2)
        await sl.shutdown_report()

    asyncio.run(main())
