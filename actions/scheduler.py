from typing import List, Optional, Dict, Any, Tuple
import logging
import sys

# Configure logging for this module if not already done globally
log = logging.getLogger(__name__)

# --- Declarations and Logic ---

class Field:
    def __init__(self, key: str, label: str, required: bool = False):
        self.key = key
        self.label = label
        self.required = required
            
def get_declaration(provider_id: str) -> Optional[Dict[str, Any]]:
    """Mock implementation returning None or valid structure."""
    if provider_id == "demo_provider":
        return {
            "needs": (
                Field("api_key", "API Key", True),
                Field("endpoint", "Endpoint", False),
            )
        }
    return None

def get_catalog_entry(provider_id: str) -> Dict[str, Any]:
    """Mock implementation for catalog entries."""
    if provider_id == "local_demo":
        return {"local": True}
    elif provider_id == "hosted_service":
        return {"local": False}
    else:
        return {}

def missing_fields(provider_id: str, cfg: dict) -> List[str]:
    """
    Checks configuration against required fields for a given provider.
    
    Logic:
    1. Get the declaration (schema) for the provider. If none, no missing fields to check via schema.
    2. Iterate through required fields in the declaration and see if they are empty in cfg.
    3. Special case: For non-local providers (hosted services), enforce 'api_key' strictly even if not in schema,
       to avoid sending 401 requests immediately.
    """
    decl = get_declaration(provider_id)
    
    # If no declaration exists, assume no specific required fields are defined here
    if decl is None:
        return []

    out = [f.label for f in decl.get("needs", ())
           if isinstance(f, Field) and f.required
           and not str(cfg.get(f.key, "")).strip()]

    # The key is optional for the provider — local servers take none — and is
    # not optional for a hosted service, which refuses every request without
    # one. Reporting it here keeps a keyless MiniMax off the ladder instead of
    # spending a round trip on a 401 each time.
    if (get_catalog_entry(provider_id).get("local") is False
            and not str(cfg.get("api_key", "")).strip()):
        out.append("API key")
        
    return out


def start_scheduler_daemon():
    """
    Helper to ensure scheduler is started once at application level.
    This acts as a marker for when the background work daemon should be initialized.
    
    In a real monolithic app like 'Bob', this might initialize a thread or asyncio task 
    that runs the `missing_fields` check periodically or on event triggers.
    """
    log.info("Starting scheduler daemon (placeholder implementation).")
    
    # Placeholder for actual daemon startup logic
    # This would typically set up a background thread, asyncio task, or process pool
    try:
        # Example of what might be started:
        # from threading import Thread
        # def _run_loop():
        #     while True:
        #         missing_fields("hosted_service", {"api_key": "secret"})
        #         time.sleep(60)
        # t = Thread(target=_run_loop, daemon=True)
        # t.start()
        
        # For now, just logging success to show it was called without error
        pass
        
    except Exception as e:
        log.error(f"Failed to start scheduler daemon: {e}", exc_info=True)
        raise

if __name__ == "__main__":
    # Basic test if run directly
    test_cfg = {}
    missing = missing_fields("hosted_service", test_cfg)
    print(f"Missing fields for hosted_service with empty cfg: {missing}")
    
    start_scheduler_daemon()
