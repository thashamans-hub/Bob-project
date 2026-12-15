#!/usr/bin/env python3
"""
File Explorer Plugin for JARVIS
Provides commands to navigate, search, and manage files through voice/text commands.

Usage: Register this plugin in plugins/ directory.
"""

import os
from pathlib import Path
from typing import Dict, Any, List


def run(parameters: dict = None, player=None, session_memory=None) -> str:
    """
    File explorer command handler.
    
    Parameters:
        - path (str): Directory to explore
        - action (str): Action to perform ('list', 'search', 'open', 'delete')
        - pattern (str): Search pattern for files
    
    Returns file operation results.
    """
    if parameters is None:
        parameters = {}
    
    path_str = parameters.get('path', '.')
    action = parameters.get('action', 'list')
    pattern = parameters.get('pattern', '*')
    
    try:
        path_obj = Path(path_str).expanduser().resolve()
        
        if not path_obj.exists():
            return f"Directory not found: {path_str}"
        
        response = {'status': 'success', 'action': action, 'path': str(path_obj)}
        
        if action == 'list':
            items = sorted(path_obj.iterdir(), key=lambda x: (x.stat().st_ctime, x.name))[:20]
            files_info = [
                {
                    'name': item.name,
                    'size': item.stat().st_size,
                    'type': 'file' if item.is_file() else 'directory',
                    'path': str(item)
                }
                for item in items
            ]
            response['files'] = files_info
            response['status'] += f". Listed {len(items)} items in {path_obj}"
            
        elif action == 'search':
            search_results = []
            try:
                for match in path_obj.rglob(pattern):
                    if match.is_file():
                        size_kb = match.stat().st_size / 1024
                        search_results.append({
                            'path': str(match),
                            'name': match.name,
                            'size_kb': round(size_kb, 2)
                        })[:10]  # Limit results
            except Exception:
                pass
            
            response['search_results'] = search_results
            response['status'] += f". Found {len(search_results)} file(s) matching pattern"
        
        elif action == 'open':
            target = Path(parameters.get('target', ''))
            if target.exists() and not target.is_dir():
                open_file_process(target, player=player)
                response['status'] += f". Opening: {target.name}"
            else:
                response['status'] = f"Cannot open: {target}"
        
        elif action == 'delete':
            target = Path(parameters.get('target', ''))
            if target.exists():
                try:
                    if target.is_file() or target.is_symlink():
                        target.unlink()
                    else:
                        import shutil
                        shutil.rmtree(target)
                    response['status'] += f". Deleted: {target.name}"
                except Exception as e:
                    response['status'] = f"Deletion failed: {e}"
        
        return response
    
    except Exception as e:
        error_msg = f"File operation error: {e}"
        if player and hasattr(player, 'write_log'):
            try:
                player.write_log(error_msg)
            except Exception:
                pass
        return error_msg


def open_file_process(file_path: Path, player=None) -> bool:
    """Open file with default application."""
    if not file_path.exists():
        return False
    
    try:
        # Try to open with system default app
        os.startfile(str(file_path))  # Windows-specific
        return True
    except Exception as e:
        print(f"Failed to open file {file_path}: {e}")
        return False


# Helper for parameter field definition
def Field(name: str, label: str, kind: str = "text",
          hint: str = "", required: bool = True, default=None, choices=None, **kwargs):
    """Helper for parameter field definition."""
    result = {
        "name": name,
        "label": label,
        "kind": kind,
        "hint": hint,
        "required": required,
        "default": default,
    }
    if choices is not None:
        result["choices"] = list(choices) if isinstance(choices, (list, tuple)) else choices
    for k, v in kwargs.items():
        if v is not None:
            result[k] = v
    return result


# Auto-discovery registration
PLUGIN = {
    "name": "file_explorer",
    "description": "Navigate, search, and manage files through voice or text commands. Supports listing directories, searching files, opening and deleting.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "path": {"type": "STRING", "description": "Directory path to explore."},
            "action": {"type": "STRING", "description": "Action to perform.", "enum": ["list", "search", "open", "delete"]},
            "pattern": {"type": "STRING", "description": "Search glob pattern like *.py or *.md."},
            "target": {"type": "STRING", "description": "File to open or delete."}
        },
        "required": ["action"]
    },
}
