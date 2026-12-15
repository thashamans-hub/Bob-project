"""
Elite Optimizer Plugin - AI system optimization and performance monitoring
Provides real-time performance tracking, resource management, and adaptive tuning
"""

import asyncio
import logging
from typing import Optional, List, Dict, Any, Callable, Awaitable
from dataclasses import dataclass, field
import os
import time
import json
import traceback

logger = logging.getLogger(__name__)


@dataclass
class ResourceMetrics:
    """Resource utilization metrics"""
    cpu_usage: float = 0.0
    memory_usage: float = 0.0
    disk_io: float = 0.0
    network_io: float = 0.0
    gpu_usage: Optional[float] = None
    timestamp: float = field(default_factory=time.time)


@dataclass
class OptimizationState:
    """Optimization state tracking"""
    active: bool = False
    target_fps: int = 60
    target_latency_ms: int = 100
    current_load: float = 0.0
    bottlenecks: List[str] = field(default_factory=list)


class EliteOptimizer:
    """Elite performance optimizer for the system"""

    def __init__(self, name: str = "elite_optimizer", verbose: bool = True):
        self.name = name
        self.verbose = verbose
        self._state = OptimizationState()
        self._metrics_history: List[ResourceMetrics] = []
        self._callbacks: List[Callable[[OptimizationState], None]] = []
        self._is_running = False
        
    def register_callback(self, callback: Callable[[OptimizationState], None]) -> None:
        """Register a callback for optimization state changes"""
        self._callbacks.append(callback)

    async def _collect_metrics(self) -> ResourceMetrics:
        """Collect system resource metrics"""
        try:
            import psutil
            cpu_usage = psutil.cpu_percent(interval=0.1) / 100.0
            mem_info = psutil.virtual_memory()
            mem_usage = mem_info.percent / 100.0
            
            return ResourceMetrics(
                cpu_usage=cpu_usage,
                memory_usage=mem_usage,
                disk_io=0.0,
                network_io=0.0,
                gpu_usage=None,
                timestamp=time.time()
            )
        except ImportError:
            logger.warning("psutil not available, using placeholder metrics")
            return ResourceMetrics(cpu_usage=0.1, memory_usage=0.3)

    async def _detect_bottlenecks(self, metrics: ResourceMetrics) -> List[str]:
        """Detect performance bottlenecks"""
        bottlenecks = []
        
        if metrics.cpu_usage > 0.8:
            bottlenecks.append("CPU saturated")
        if metrics.memory_usage > 0.85:
            bottlenecks.append("Memory pressure high")
            
        return bottlenecks

    async def _optimize_resources(self, state: OptimizationState) -> None:
        """Apply resource optimizations"""
        try:
            import psutil
            import gc
            
            if self.verbose:
                logger.info(f"Optimizing resources for {self.name}")
                
            # Force garbage collection
            gc.collect()
            
            # Adjust process priority if available
            try:
                import resource
                old_priority = resource.getrlimit(resource.RLIMIT_NICE)
                new_priority = (0, old_priority[0] - 10)
                resource.setrlimit(resource.RLIMIT_NICE, new_priority)
                logger.debug(f"Process priority adjusted")
            except Exception:
                pass
                
        except ImportError:
            if self.verbose:
                logger.warning("Cannot adjust resources without psutil/resource modules")

    async def _apply_adaptive_tuning(self, metrics: ResourceMetrics) -> None:
        """Apply adaptive tuning based on current load"""
        try:
            import asyncio
            
            target_latency = 0.1  # seconds (100ms target)
            current_interval = max(0.05, 0.1 * (1 + metrics.cpu_usage))
            
            if self.verbose and metrics.cpu_usage < 0.6:
                logger.info(f"Adaptive tuning: interval set to {current_interval:.3f}s")
                
        except Exception as e:
            logger.error(f"Failed to apply adaptive tuning: {e}")

    async def _evaluate_optimization(self, state: OptimizationState) -> bool:
        """Evaluate if optimization is still needed"""
        return self._state.active and self._state.current_load > 0.5

    async def _notify_callbacks(self, state: OptimizationState) -> None:
        """Notify all registered callbacks about state change"""
        for callback in self._callbacks:
            try:
                await asyncio.get_event_loop().run_in_executor(
                    None, lambda: callback(state) if callable(callback) else callback()
                )
            except Exception as e:
                logger.error(f"Callback error: {e}")

    def _check_metrics_threshold(self, metrics: ResourceMetrics) -> bool:
        """Check if metrics exceed safe thresholds"""
        return (metrics.cpu_usage > 0.85 or 
                metrics.memory_usage > 0.90 or
                metrics.disk_io > 0.75)

    async def run_monitoring_loop(self, interval: float = 1.0) -> None:
        """Run the optimization monitoring loop"""
        while self._state.active:
            try:
                await asyncio.sleep(interval)
                
                if self._state.active:
                    metrics = await self._collect_metrics()
                    
                    # Check thresholds
                    if self._check_metrics_threshold(metrics):
                        logger.warning(f"High resource usage detected: {metrics}")
                        self._state.bottlenecks.clear()
                        
                    state = OptimizationState(
                        active=True,
                        current_load=max(metrics.cpu_usage, metrics.memory_usage),
                        bottlenecks=await self._detect_bottlenecks(metrics)
                    )
                    
                    self._state = state
                    
                    # Notify callbacks
                    await self._notify_callbacks(state)
                    
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Monitoring loop error: {e}")
                if self.verbose:
                    import traceback
                    logger.error("Full traceback:")
                    traceback.print_exc()

    async def start(self, duration: Optional[int] = None) -> None:
        """Start optimization monitoring"""
        if self._is_running:
            logger.warning("Optimizer already running")
            return
            
        self._state.active = True
        self._is_running = True
        logger.info(f"Elite Optimizer {self.name} started")
        
        try:
            loop = asyncio.get_event_loop()
            
            if duration:
                await asyncio.sleep(duration)
            
            if self._state.active:
                await self.run_monitoring_loop(interval=0.5)
                
        except Exception as e:
            logger.error(f"Optimizer error during start: {e}")
        finally:
            if not self._state.active:
                await self.stop()

    async def stop(self) -> None:
        """Stop optimization monitoring"""
        self._state.active = False
        self._is_running = False
        logger.info(f"Elite Optimizer {self.name} stopped")
