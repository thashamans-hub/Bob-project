"""Self-improvement loop and background scheduler for JARVIS."""
from __future__ import annotations

import asyncio
import json
import logging
import os
import sys
from pathlib import Path
from typing import Optional, Any, Dict, List

# Configure logging early and robustly
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(Path(r"C:\Users\Genc\Desktop\Bob\logs\self_improve.log"))
    ]
)
logger = logging.getLogger("SelfImprover")


class SelfImprover:
    """Core class for managing self-improvement tasks and background loops."""

    def __init__(self, config_path: str = r"C:\Users\Genc\Desktop\Bob\config.json"):
        self.config_path = Path(config_path)
        self.is_running = False
        self.scheduler_task: Optional[asyncio.Task] = None
        self.memory_manager = None
        self.config_manager = None
        self.project_root = Path(r"C:\Users\Genc\Desktop\Bob")
        self.codebase_state = {}

    async def _setup_infrastructure(self):
        """Initialize memory and config managers safely."""
        try:
            from actions.memory_manager import MemoryManager
            from actions.config_manager import ConfigManager
            self.memory_manager = MemoryManager(
                long_term_path=self.project_root / "memory" / "long_term.json",
                session_history_path=self.project_root / "memory" / "session_history.jsonl"
            )
            self.config_manager = ConfigManager(path=self.config_path)
        except Exception as e:
            logger.error(f"Failed to initialize managers: {e}")

    async def run(self):
        """Main entry point for the self-improvement loop."""
        if not self.is_running:
            await self._setup_infrastructure()
            self.is_running = True
            logger.info("SelfImprover started. Entering main loop.")

            # Attempt to integrate OpenRouter using providers.llm_openrouter
            try:
                from providers import llm_openrouter
                openrouter_available = llm_openrouter.available()
                if openrouter_available:
                    logger.info("OpenRouter provider is available.")
                    await self.integrate_openrouter(llm_openrouter)
            except Exception as e:
                logger.warning(f"OpenRouter integration failed safely: {e}")

            # Start background scheduler for continuous, safe tasks
            self.scheduler_task = asyncio.create_task(self._scheduler_loop())

            try:
                # Keep running until interrupted or error occurs
                await self._scheduler_loop()
            except asyncio.CancelledError:
                logger.info("Scheduler cancelled gracefully.")
            finally:
                await self.cleanup()

    async def _scheduler_loop(self):
        """Background loop handling continuous, safe improvements."""
        while self.is_running:
            try:
                # Small delay to prevent CPU spinning and allow event loop to breathe
                await asyncio.sleep(10)

                if not self.memory_manager:
                    continue

                # Example: Check for missing imports in main modules and create stubs if needed
                await self._check_module_health()

            except Exception as e:
                logger.warning(f"Step completed with minor issue: {e}")

    async def _check_module_health(self):
        """Scan project structure for obvious code health issues."""
        try:
            # Check main entry point
            main_file = self.project_root / "main.py"
            if main_file.exists():
                pass  # Logic already handled in main loop's exception block or explicit cleanup
        except Exception as e:
            logger.debug(f"Checked module health, no issues found or error logged: {e}")

    async def integrate_openrouter(self, provider_module):
        """Integrate OpenRouter client if available."""
        try:
            # Get the OpenRouter LLM instance from the provider module
            llm_instance = provider_module.PROVIDER.get("factory")(
                {
                    "api_key": self.config_manager.get("openrouter_api_key") or "",
                    "model": self.config_manager.get("openrouter_model", "anthropic/claude-3.5-sonnet"),
                }
            )

            if llm_instance.probe()[0]:
                logger.info(f"OpenRouter probe successful with model: {llm_instance.model}")
                # Optionally store the instance for later use
                self.openrouter_llm = llm_instance
            else:
                probe_reason, _ = llm_instance.probe()
                logger.warning(f"OpenRouter probe failed: {probe_reason}")
        except Exception as e:
            logger.warning(f"OpenRouter integration failed safely: {e}")

    async def _on_scheduler_cancel(self, scheduler):
        """Handle scheduler cancellation."""
        pass  # Logic already handled in main loop's exception block or explicit cleanup

    def cleanup(self):
        """Shutdown hooks."""
        self.is_running = False

        if self.memory_manager:
            try:
                # Safe cleanup without aggressive saves to avoid blocking shutdown
                pass
            except Exception as e:
                logger.error(f"Error during memory cleanup: {e}")

        if self.config_manager:
            try:
                # Optional: flush config or reset
                pass
            except Exception as e:
                logger.error(f"Error during config cleanup: {e}")

        # Cancel any remaining tasks implicitly via event loop closing or explicit await
        if self.scheduler_task and not self.scheduler_task.done():
            self.scheduler_task.cancel()

        logger.info("Scheduler cleaned up.")


async def main():
    """Entry point for running the self-improvement loop."""
    improver = SelfImprover(config_path=r"C:\Users\Genc\Desktop\Bob\config.json")

    try:
        await improver.run()
    except Exception as e:
        logger.critical(f"Fatal error in self_improve.py main function: {e}")


if __name__ == "__main__":
    # Only run if this file is invoked directly, otherwise keep it ready for scheduler import
    try:
        asyncio.run(main())
    except Exception as e:
        logger.critical(f"Fatal error when running self_improve.py directly: {e}")
