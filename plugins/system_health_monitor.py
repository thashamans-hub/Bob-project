#!/usr/bin/env python3
"""
System Health Monitor Plugin
Monitors system resources (CPU, RAM, disk, GPU) and generates reports.

Usage: Register in plugins/ directory for auto-discovery.
"""

import os
import psutil
import time
from typing import Dict, Any


def run(parameters: dict = None, player=None, session_memory=None) -> str:
    """
    System health monitoring handler.
    
    Parameters:
        - duration (int): Monitoring duration in seconds
        - interval (float): Sample interval in seconds
    
    Returns system resource usage summary.
    """
    if parameters is None:
        parameters = {}
    
    duration = float(parameters.get('duration', 5))
    interval = float(parameters.get('interval', 0.5))
    
    response = {
        'status': 'System health monitoring started',
        'duration_seconds': duration,
        'sample_interval': interval,
        'metrics': []
    }
    
    try:
        start_time = time.time()
        
        while (time.time() - start_time) < duration:
            metrics = {
                'timestamp': time.strftime('%H:%M:%S'),
                'cpu_percent': round(psutil.cpu_percent(interval=0.1), 2),
                'memory_percent': round(psutil.virtual_memory().percent, 2),
                'disk_usage': round(psutil.disk_usage('/').percent, 2),
            }
            
            # Add GPU metrics if available
            try:
                import torch
                metrics['gpu_available'] = torch.cuda.is_available()
            except ImportError:
                pass
            
            response['metrics'].append(metrics)
            
            # Check if duration completed
            if (time.time() - start_time) >= duration:
                break
            
            time.sleep(interval)
        
        # Calculate averages
        if len(response['metrics']) > 1:
            avg_metrics = {
                'avg_cpu_percent': round(
                    sum(m['cpu_percent'] for m in response['metrics']) / len(response['metrics']), 2),
                'avg_memory_percent': round(
                    sum(m['memory_percent'] for m in response['metrics']) / len(response['metrics']), 2),
                'avg_disk_usage': response['disk_usage']
            }
            response['averages'] = avg_metrics
        
        response['status'] += f" collected over {duration} seconds"
        
    except Exception as e:
        response['status'] = f"Monitoring error: {str(e)}"
    
    return response


# Helper for parameter field definition
def Field(name: str, label: str, kind: str = "text", 
          hint: str = "", default=None):
    """Helper for parameter field definition."""
    return {
        "name": name,
        "label": label,
        "kind": kind,
        "hint": hint,
        "default": default
    }


# Auto-discovery registration
PLUGIN = {
    "name": "system_health_monitor",
    "description": "Monitors system resources (CPU, RAM, disk) and generates health reports with resource usage metrics.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "duration": Field(name="duration", label="Monitoring Duration", kind="number", default=5),
            "interval": Field(name="interval", label="Sample Interval", kind="number", default=0.5),
        },
    },
}
