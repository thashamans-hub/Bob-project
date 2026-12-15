import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class ConfigManager:
    """
    Centralized configuration manager for the JARVIS/Bob system.
    Handles reading/writing local JSON settings and syncing with long-term memory.
    Follows BOB principle: silent, robust state management.
    """
    
    def __init__(self, base_path: Optional[str] = None):
        """
        Initialize the config manager.
        
        Args:
            base_path: Root directory for configuration files (defaults to project root or current dir).
        """
        self.base_path = Path(base_path) if base_path else Path.cwd()
        self.long_term_memory_path = self.base_path / "memory" / "long_term.json"
        self.config_cache: Dict[str, Any] = {}
        self.locked_paths: Dict[str, str] = {}

        # Initialize standard config structure
        self._ensure_base_structure()
        
        logger.info(f"ConfigManager initialized at {self.base_path}")

    def _ensure_base_structure(self):
        """Create necessary directories if they don't exist."""
        dirs_to_create = [
            "memory",
            "configs"
        ]
        for d in dirs_to_create:
            path = self.base_path / d
            try:
                path.mkdir(parents=True, exist_ok=True)
            except OSError as e:
                logger.warning(f"Failed to create directory {path}: {e}")

    def load_from_memory(self) -> Dict[str, Any]:
        """
        Sync configuration with the long-term memory file.
        Reads identity, preferences, project paths, and notes from long_term.json.
        
        Returns:
            A dictionary containing the merged configuration state.
        """
        config_state = {
            "system": {
                "running": True,
                "mode": "continuous_20h"
            },
            "paths": {}
        }

        try:
            if self.long_term_memory_path.exists():
                with open(self.long_term_memory_path, 'r', encoding='utf-8') as f:
                    memory_data = json.load(f)
                
                # Extract relevant fields from memory to config
                identity = memory_data.get("identity", {})
                preferences = memory_data.get("preferences", {})
                projects = memory_data.get("projects", {})
                notes = memory_data.get("notes", {})

                # Construct path mappings based on memory content
                current_project_path = projects.get("active project path", str(self.base_path))
                
                config_state["paths"]["current_project"] = current_project_path
                config_state["paths"]["installation_root"] = self.base_path
                config_state["paths"]["long_term_memory"] = str(self.long_term_memory_path)
                
                # Override identity/language if present in memory
                if identity.get("language"):
                    config_state["identity"]["language"] = identity["language"]
                    
                # Store satisfaction level (important for task priority logic)
                sat_level = preferences.get("user satisfaction level", "normal")
                config_state["system"]["satisfaction"] = sat_level
                
                # Continuous work demand flags
                continuous_demand_active = notes.get("continuous work demand status", "") in ["active_20h_push", "true", True]
                if continuous_demand_active:
                    config_state["system"]["continuous_work_mode"] = True
                    
            else:
                logger.info("Long-term memory file not found. Using default empty state.")
                
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse long-term memory JSON: {e}")
            config_state["system"]["error_loading_memory"] = str(e)
        except Exception as e:
            logger.exception(f"Unexpected error while loading from memory: {e}")
            
        self.config_cache = config_state
        return config_state

    def get_project_path(self, project_type: str = "active") -> str:
        """
        Retrieve the active project path based on configuration.
        
        Args:
            project_type: Type of project path to retrieve (e.g., 'active', 'main', 'bob').
            
        Returns:
            The resolved absolute path string.
        """
        cache = self.load_from_memory()
        paths = cache.get("paths", {})
        
        mapping = {
            "active": "current_project",
            "main": "current_project", # Often used interchangeably in this context
            "bob": "current_project",
            "root": "installation_root"
        }
        
        key = mapping.get(project_type, "current_project")
        return paths.get(key, str(self.base_path))

    def update_satisfaction_level(self, level: str):
        """
        Update the user satisfaction level in the active config cache.
        This is a lightweight operation; heavy writes go to long-term memory via separate sync.
        
        Args:
            level: String representation of satisfaction (e.g., "extremely low", "annoyed").
        """
        self.config_cache["system"]["satisfaction"] = level
        logger.info(f"Satisfaction level updated to: {level}")

    def get_config(self, key: str, default: Any = None) -> Any:
        """
        Safely retrieve a config value.
        
        Args:
            key: Dot-notation key (e.g., 'system.mode').
            default: Value to return if key not found.
            
        Returns:
            The configuration value or default.
        """
        cache = self.load_from_memory()
        parts = key.split('.')
        value = cache
        
        for part in parts:
            if isinstance(value, dict):
                value = value.get(part, default)
            else:
                return default
                
        return value

    def save_memory_snapshot(self):
        """
        Ensure the long-term memory file reflects the current config state.
        In a real application, this might involve writing back preferences updated elsewhere.
        For now, it ensures the path references in memory are consistent.
        """
        try:
            # Read existing memory if possible to avoid overwriting unrelated fields blindly
            old_memory = {}
            if self.long_term_memory_path.exists():
                with open(self.long_term_memory_path, 'r', encoding='utf-8') as f:
                    old_memory = json.load(f)
            
            # Update specific known keys in the old memory structure
            updated_memory = old_memory.copy()
            
            # Ensure paths section is fresh
            if "projects" not in updated_memory:
                updated_memory["projects"] = {}
                
            if "active project path" in self.config_cache.get("paths", {}):
                updated_memory["projects"]["active project path"] = self.config_cache["paths"]["current_project"]
                
            # Write back atomically
            temp_path = str(self.long_term_memory_path) + ".tmp"
            with open(temp_path, 'w', encoding='utf-8') as f:
                json.dump(updated_memory, f, indent=4, ensure_ascii=False)
            
            Path(temp_path).replace(self.long_term_memory_path)
            logger.info("Memory snapshot updated successfully.")
            
        except Exception as e:
            logger.exception(f"Failed to save memory snapshot: {e}")

    def reload(self):
        """Force a full reload of configuration from memory file."""
        self.load_from_memory()
        logger.debug("ConfigManager reloaded.")
