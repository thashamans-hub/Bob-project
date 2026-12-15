from logging import getLogger
import os
import time
import json
from typing import Optional, Dict, Any, Tuple, Callable

logger = getLogger("EnginePipeline")


class EnginePipeline:
    def __init__(self,
                 audio_device_manager: Any,
                 memory_manager: Any,
                 shutdown_callback: Optional[Callable] = None):
        """
        Initializes the engine pipeline.
        
        Args:
            audio_device_manager: Manager for accessing audio input.
            memory_manager: Manager for long-term and session memory interactions.
            shutdown_callback: Optional function to call on graceful shutdown.
        """
        self.audio_device_manager = audio_device_manager
        self.memory_manager = memory_manager
        self.shutdown_callback = shutdown_callback
        self._is_running = True

    def update_memory(self, key: str, data: Dict[str, Any]):
        """Safely updates memory with new data or logs failure."""
        try:
            # Example logic: save to long term memory or session history based on config
            if self.memory_manager:
                self.memory_manager.update(key, data)
            logger.debug(f"Memory updated for key: {key}")
        except Exception as e:
            logger.error(f"Memory update failed: {e}")

    def shutdown(self):
        """Gracefully shuts down the pipeline."""
        self._is_running = False
        if self.audio_device_manager.device and hasattr(self.audio_device_manager.device, 'close'):
            try:
                self.audio_device_manager.device.close()
            except Exception as e:
                logger.warning(f"Error closing audio device: {e}")
        
        logger.info("EnginePipeline shutdown complete.")

    def run_loop(self):
        """
        Main background loop. 
        Checks for events, processes audio, updates memory if needed.
        Follows BOB principle: continuous silent work where appropriate.
        """
        if not self._is_running:
            return
        
        while self._is_running:
            try:
                # Simulate or actual waiting logic depends on implementation in AudioDevices
                audio_data, ts = self.audio_device_manager.get_next_frame()
                
                if audio_data:
                    frame_result = self.process_audio_frame(audio_data, ts)
                    
                    # Logic to decide when to interrupt or act based on frame_result
                    # Example: if frame_result indicates voice activity or error
                    if "error" not in frame_result:
                        # Check memory for active tasks
                        task_context = self.memory_manager.get_active_task()
                        if task_context and task_context.get("priority", 0) > 5:
                            # High priority task triggers immediate action handling here
                            pass

                # Sleep to avoid CPU spinning (unless blocking IO is handled by get_next_frame)
                import time
                time.sleep(0.01)
                
            except KeyboardInterrupt:
                logger.info("KeyboardInterrupt received, stopping loop.")
                break
            except Exception as e:
                logger.exception(f"Unexpected error in run_loop: {e}")
                # Continue running unless fatal; adhere to "continuous work demand" vs stability
                continue
        
        self.shutdown()
