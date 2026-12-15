"""Stop all background tasks and clean up resources."""
import asyncio
import logging
from pathlib import Path
import traceback

logger = logging.getLogger(__name__)


class BackgroundWorker:
    """Manages background tasks with graceful shutdown capabilities."""

    def __init__(self, path: str):
        self.path = Path(path)
        self.running = False
        self.scheduler = None
        self._tasks = []
        self._initialized = False

    async def initialize(self):
        """Initialize the worker components."""
        if not self.path.exists():
            logger.error(f"Initialization failed: Path {self.path} does not exist.")
            return False
        
        # Initialize scheduler if needed (placeholder for existing implementation)
        # self.scheduler = Scheduler()
        
        self._initialized = True
        return True

    async def run(self):
        """Main loop to manage tasks."""
        try:
            self.running = True
            logger.info(f"BackgroundWorker started for path: {self.path}")
            
            while self.running:
                # Placeholder logic for continuous monitoring or task scheduling
                # await asyncio.sleep(1) 
                
                # Example of managing a long-running sub-task
                if self._tasks and not any(t.done() for t in self._tasks):
                    pass # Process tasks
                
                # Simple heartbeat or status update could go here
                
        except Exception as e:
            logger.error(f"Unexpected error in main loop: {e}")
            traceback.print_exc()
            
        finally:
            await self.cleanup()

    async def cleanup(self):
        """Stop all background tasks and clean up resources."""
        if not self.running:
            return
            
        logger.info("Cleaning up BackgroundWorker...")
        self.running = False
        
        # Stop scheduler if initialized
        if self.scheduler:
            try:
                self.scheduler.stop()
            except Exception as e:
                logger.error(f"Error stopping scheduler: {e}")

        # Cancel and wait for all pending tasks
        for task in self._tasks:
            task.cancel()
            
        # Wait for cancellation to propagate
        for task in self._tasks:
            try:
                await task  # Await the task to let CancelledError propagate
            except asyncio.CancelledError:
                pass

        logger.info("BackgroundWorker stopped gracefully.")


async def main():
    """Entry point when executed directly or imported."""
    base_path = Path(r"C:\Users\Genc\Desktop\Bob")
    
    # Check if the base path exists before proceeding
    if not base_path.exists():
        logger.error(f"Error: Base path {base_path} does not exist.")
        print(f"Error: Base path {base_path} does not exist.")
        return

    worker = BackgroundWorker(str(base_path))
    
    try:
        success = await worker.initialize()
        if not success:
            return
            
        # Start the background worker loop as a task
        task = asyncio.create_task(worker.run())
        
        # Monitor the main process thread briefly to allow graceful shutdown via signals or logic
        # Using sleep with interrupt handling similar to the previous context but ensuring resource safety
        await asyncio.sleep(86400)  # Run indefinitely as per user preference (24h+)
        
    except KeyboardInterrupt:
        logger.info("Received interrupt signal.")
        worker.running = False
        if task and not task.done():
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
    except Exception as e:
        logger.critical(f"Fatal error in main loop: {e}")
        traceback.print_exc()

def runner():
    """Convenience function to start the worker."""
    asyncio.run(main())
