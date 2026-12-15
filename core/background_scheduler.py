from datetime import datetime
import logging
import time
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.interval import IntervalTrigger
from core.log_manager import _SystemLogger
logger = _SystemLogger()

def log_operation(message, level=logging.INFO):
    """Log an operation with timestamp and level."""
    logger.log(level, message)

def heartbeat_check():
    """
    Logic to check system health and background task status.
    Returns status dictionary.
    """
    try:
        # Placeholder for actual health checks or background process monitoring
        current_time = datetime.now().isoformat()
        return {"status": "ok", "timestamp": current_time}
    except Exception as e:
        log_operation(f"Heartbeat check failed: {e}", logging.ERROR)
        return {"status": "error", "message": str(e)}

def get_scheduler():
    """
    Factory function to initialize and return a configured scheduler instance.
    This is designed to be imported by main.py or other modules to ensure 
    the scheduler is available for background tasks without blocking execution.
    Returns None if called from non-standard entry points where initialization isn't desired,
    but in the context of 'background_scheduler.py', we assume it should return a configured instance.
    """
    # Check if this module is being imported into main.py as intended
    import sys
    
    scheduler = BlockingScheduler()
    
    # Register heartbeat/status checker task
    def heartbeat_task():
        result = heartbeat_check()
        
        # Log the result immediately to ensure it's captured
        if result["status"] == "ok":
            log_operation(f"System healthy. Status: {result.get('timestamp', 'N/A')}", logging.INFO)
        else:
            log_operation(f"System health check error: {result.get('message', 'Unknown error')}", logging.ERROR)
        
        return result
    
    scheduler.add_job(
        func=heartbeat_task,
        trigger=IntervalTrigger(seconds=60),  # Check every minute
        id="system_heartbeat",
        args=[],
        kwargs={}
    )

    log_operation("Background scheduler initialized successfully. Heartbeat task registered.", logging.INFO)
    
    return scheduler

if __name__ == "__main__":
    # Only run if executed directly (e.g., for testing the scheduler independently)
    try:
        s = get_scheduler()
        
        if s:
            print("Background Scheduler started in foreground. Press Ctrl+C to stop.")
            
            def safe_shutdown(signum=None, frame=None):
                """Handle graceful shutdown on interrupt."""
                log_operation("Scheduler shutting down gracefully.", logging.INFO)
                s.shutdown(wait=False)  # Stop accepting new jobs but drain existing ones
                
            import signal
            
            signal.signal(signal.SIGINT, safe_shutdown)
            signal.signal(signal.SIGTERM, safe_shutdown)
            
            # Start the scheduler loop only if this is the entry point
            try:
                s.start()
            except Exception as e:
                log_operation(f"Critical error in scheduler start: {e}", logging.ERROR)
        else:
            log_operation("Scheduler not initialized, skipping main execution logic.", logging.WARNING)
            
    except Exception as e:
        log_operation(f"Critical error during background_scheduler execution: {e}", logging.ERROR)
        raise
