from asyncio import AbstractEventLoop, Event, Future, TimeoutError, wrap_future
from concurrent.futures import ThreadPoolExecutor, Future as ConcurrentFuture
from typing import Callable, Optional, Any, Dict, List
import time
import logging
import traceback
import multiprocessing

logger = logging.getLogger(__name__)


class BackgroundWorker:
    """Manages a thread pool for executing background tasks asynchronously."""

    def __init__(self, loop: AbstractEventLoop = None, max_workers: int = 5):
        self._loop = loop or None
        # If no loop is provided, we assume we are in the main asyncio loop context
        # but we need to get it. However, ThreadPoolExecutor creation requires a running loop.
        # If passed explicitly, use it. If not, try to get one.
        if loop:
            self._loop = loop
        else:
            try:
                self._loop = asyncio.get_running_loop()
            except RuntimeError:
                # No running event loop found (common in script entry points before async starts)
                # We will wait for a loop or default to creating one if possible, 
                # but ThreadPoolExecutor usually requires an existing loop.
                self._loop = None

        self._max_workers = max_workers
        self._executor: Optional[ThreadPoolExecutor] = None
        self._shutdown_event = Event()
        
        try:
            # Check if a loop is available before creating executor
            if self._loop is None:
                 raise RuntimeError("No event loop available to create ThreadPoolExecutor.")
            
            self._executor = ThreadPoolExecutor(max_workers=max_workers, loop=self._loop)
        except Exception as e:
            logger.error(f"Failed to initialize Thread Pool Executor: {e}")
            traceback.print_exc()
            self._executor = None

    def __call__(self, func: Callable, *args, **kwargs) -> Future:
        """Submit a task and return an asyncio Future wrapping the concurrent result."""
        if self._executor is None or not self._loop:
            raise RuntimeError("ThreadPool not initialized or no event loop available.")
        
        # Submit to thread pool
        concurrent_future = self._executor.submit(func, *args, **kwargs)
        
        # Wrap in asyncio Future
        try:
            return wrap_future(concurrent_future, loop=self._loop)
        except Exception as e:
            logger.error(f"Failed to wrap future for task: {e}")
            raise

    def shutdown(self, wait: bool = True, cancel_futures: bool = False):
        """Shutdown the pool."""
        if self._executor is None:
            return
        
        try:
            # Optional logic to handle futures if needed before shutdown
            if not cancel_futures and self._executor.futures:
                for future in list(self._executor.futures.values()):
                    if future.running():
                        pass # Could add logic here, but standard shutdown waits
        
            self._executor.shutdown(wait=wait)
            self._executor = None
        except Exception as e:
            logger.error(f"Error shutting down thread pool executor: {e}")
            traceback.print_exc()

    @property
    def _threads(self):
        if self._executor:
            return getattr(self._executor, '_worker_threads', None) or []
        return []


# Global registry for background workers in the main application context
_global_worker: Optional[BackgroundWorker] = None

def get_global_background_worker() -> BackgroundWorker:
    global _global_worker
    if _global_worker is None:
        try:
            import multiprocessing
            cpu_count = multiprocessing.cpu_count()
            initial_pool_size = max(cpu_count // 2, 1)
            
            # Instantiate without immediate pool size adjustment if not needed, 
            # but the prompt implies dynamic sizing. 
            # We create a worker with default size first, then maybe adjust? 
            # The original code set it immediately.
            _global_worker = BackgroundWorker(max_workers=initial_pool_size)
        except Exception as e:
            logger.error(f"Failed to initialize global background worker: {e}")
            _global_worker = BackgroundWorker(max_workers=5) # Fallback
            
    return _global_worker
