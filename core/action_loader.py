"""Action discovery, validation, and dispatch — mirrors core/plugin_loader.py."""
from __future__ import annotations

import importlib.util
import inspect
import re
import sys
import traceback
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Any, Set

from memory.config_manager import get_plugin_enabled


META_KEYS = {"_scheduling", "_source", "_plugin", "_timeout", "_confirm", "_hidden"}

_ALLOWED_SCHEMA_KEYS = {
    "type", "description", "enum", "properties", "required",
    "items", "default", "format", "nullable", "minimum", "maximum",
}

def _clean_schema(obj):
    if not isinstance(obj, dict):
        return obj
    out = {}
    for k, v in obj.items():
        if str(k).startswith("_"):
            continue
        if k == "properties" and isinstance(v, dict):
            out[k] = {
                prop_name: {
                    pk: _clean_schema(pv)
                    for pk, pv in prop_val.items()
                    if pk in _ALLOWED_SCHEMA_KEYS
                } if isinstance(prop_val, dict) else prop_val
                for prop_name, prop_val in v.items()
            }
        else:
            out[k] = _clean_schema(v)
    return out

def strip_meta(decls: list[dict]) -> list[dict]:
    """Return a clean copy of tool declarations valid for Gemini FunctionDeclaration."""
    if isinstance(decls, str):
        return decls
    return [_clean_schema(d) for d in decls if isinstance(d, dict)]

_NAME_RE = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_]{0,63}$")


@dataclass
class ActionRecord:
    """Record for an action module."""
    name: str
    description: str = ""
    parameters: dict = field(default_factory=dict)
    handler: Optional[Callable] = None
    file: str = ""
    valid: bool = False
    error: str = ""
    scheduling: Optional[str] = None  # "WHEN_IDLE", "SILENT", or "INTERRUPT"


class ActionRegistry:
    """Registry to manage loaded actions — exposes the interface main.py expects."""

    def __init__(self, actions: dict[str, ActionRecord], logger: Callable[[str], None]):
        self._actions: Dict[str, ActionRecord] = actions  # VALID entries only
        self._all_records: List[ActionRecord] = []  # valid + invalid, for UI listing
        self._logger = logger or (lambda _msg: None)

    def names(self) -> Set[str]:
        """Return the set of all registered action names."""
        return set(self._actions.keys())

    def has(self, name: str) -> bool:
        """Check if an action is registered."""
        return name in self._actions

    def get_tool_declarations(self) -> List[dict]:
        """Return JSON-declarable tool declarations for all enabled actions."""
        decls = []
        for rec in self._actions.values():
            if get_plugin_enabled(rec.name):
                decl = {
                    "name": rec.name,
                    "description": rec.description,
                    "parameters": rec.parameters,
                }
                if rec.scheduling:
                    decl["scheduling"] = rec.scheduling
                decls.append(decl)
        return decls

    def scheduling(self, name: str) -> Optional[str]:
        """How this action's result should re-enter the conversation."""
        rec = self._actions.get(name)
        return rec.scheduling if rec else None

    def run(self, name: str, args: dict, ctx: Any = None) -> str:
        """Invoke an action by name with the given parameters."""
        rec = self._actions.get(name)
        if rec is None or not rec.valid:
            return f"Action '{name}' is not available."
        try:
            # Handler signature mirrors plugin_loader.run: (parameters, **optional_kwds)
            return _call_handler(rec.handler, args, ctx=ctx) or "Done."
        except Exception as e:
            self._logger(f"Action '{name}' crashed during handler(): {e}")
            traceback.print_exc()
            return f"Action '{name}' failed: {e}"

    def list_for_ui(self) -> List[dict]:
        """Return action records for the UI's plugin-manager tab."""
        out = []
        for rec in self._all_records:
            out.append({
                "name": rec.name,
                "description": rec.description,
                "file": rec.file,
                "valid": rec.valid,
                "error": rec.error,
                "enabled": get_plugin_enabled(rec.name) if rec.valid else False,
            })
        return out


def _call_handler(handler_fn: Callable, args: dict, ctx: Optional[dict] = None) -> Optional[str]:
    """Invoke handler() passing only the kwargs it actually declares."""
    sig = inspect.signature(handler_fn)
    
    # Build a combined dict of action args + context values for handlers that need them
    all_kwargs = dict(args)
    if ctx:
        for key in ("player", "speak", "response", "session_memory"):
            if key in ctx:
                all_kwargs[key] = ctx[key]
    
    # Check which parameters the handler actually declares
    declared_params = set(sig.parameters.keys())
    
    # Filter kwargs to what the handler declares; if it accepts **kwargs, pass extras through.
    filtered_kwargs = {}
    has_var_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values())
    for name, param in sig.parameters.items():
        if param.kind in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD):
            continue
        if name in all_kwargs:
            filtered_kwargs[name] = all_kwargs[name]

    if has_var_kw:
        for k, v in all_kwargs.items():
            if k not in filtered_kwargs:
                filtered_kwargs[k] = v

    # If handler declares 'parameters', ensure it gets the full args dict.
    if "parameters" in declared_params and "parameters" not in filtered_kwargs:
        filtered_kwargs["parameters"] = dict(args)

    return handler_fn(**filtered_kwargs) or None


def _validate(module: Any, filename: str) -> ActionRecord:
    """Returns an ActionRecord; .valid=False + .error set on any problem."""
    tool_dict = getattr(module, "TOOL", None)
    if not isinstance(tool_dict, dict):
        return ActionRecord(name=Path(filename).stem, file=filename,
                             error="Missing TOOL dict constant.")

    name = tool_dict.get("name")
    if not isinstance(name, str) or not _NAME_RE.match(name):
        return ActionRecord(name=str(name or Path(filename).stem), file=filename,
                             error="TOOL['name'] missing or not a valid identifier "
                                   "(letters/digits/underscore, must start with letter/underscore).")

    description = tool_dict.get("description")
    if not isinstance(description, str) or not description.strip():
        return ActionRecord(name=name, file=filename,
                             error="TOOL['description'] missing or empty.")

    parameters = tool_dict.get("parameters", {})
    if not isinstance(parameters, dict):
        return ActionRecord(name=name, file=filename,
                             error="TOOL['parameters'] must be a dict.")

    handler_fn = tool_dict.get("handler")
    if not callable(handler_fn):
        return ActionRecord(name=name, file=filename,
                             error="Missing callable handler function in TOOL.")

    # Optional scheduling hint. Default is None (API decides behavior).
    scheduling = tool_dict.get("scheduling")
    if isinstance(scheduling, str) and scheduling.upper() not in ("WHEN_IDLE", "SILENT", "INTERRUPT"):
        scheduling = None

    return ActionRecord(name=name, description=description.strip(), parameters=parameters,
                         handler=handler_fn, file=filename, valid=True, error="", scheduling=scheduling)


def discover_actions(directory: Path, reserved_names: set[str] | None = None, logger=print) -> ActionRegistry:
    """
    Scans directory for *.py files (skips files starting with '_', e.g. __init__.py,
    _template.py, and any shared-helper modules an author prefixes with '_').

    Import errors, validation errors, and name collisions are logged and the offending
    file is skipped — they NEVER raise out of this function and never abort the scan
    of remaining files.
    """
    core_tool_names = reserved_names or set()
    
    directory.mkdir(parents=True, exist_ok=True)
    valid: Dict[str, ActionRecord] = {}
    all_records: List[ActionRecord] = []

    files = sorted(directory.glob("*.py"), key=lambda p: p.name)  # deterministic order
    for path in files:
        if path.name.startswith("_"):
            continue
        try:
            module_name = f"actions.{path.stem}"
            spec = importlib.util.spec_from_file_location(module_name, path)
            if spec is None or spec.loader is None:
                raise ImportError("could not build import spec")
            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            try:
                spec.loader.exec_module(module)
            except Exception:
                sys.modules.pop(module_name, None)
                raise

            rec = _validate(module, path.name)

            # Name collisions: reject if colliding with core tool or duplicate action.
            if rec.valid and rec.name in core_tool_names:
                rec = ActionRecord(name=rec.name, file=path.name,
                                    error=f"Name '{rec.name}' collides with a core tool — rejected.")
            elif rec.valid and rec.name in valid:
                other = valid[rec.name].file
                rec = ActionRecord(name=rec.name, file=path.name,
                                    error=f"Name '{rec.name}' already used by action '{other}' — rejected.")

        except Exception as e:
            rec = ActionRecord(name=path.stem, file=path.name,
                                error=f"Failed to load: {e}")
            traceback.print_exc()

        all_records.append(rec)
        if rec.valid:
            valid[rec.name] = rec
            logger(f"Action loaded: {rec.name} ({path.name})")
        else:
            err = rec.error or ""
            if "Missing TOOL dict constant" in err:
                # Expected for stubs/helpers; keep console clean.
                pass
            else:
                logger(f"Action rejected: {path.name} — {err}")

    registry = ActionRegistry(valid, logger)
    registry._all_records = all_records

    rejected = [r for r in all_records if not r.valid]
    stub_rejects = [r for r in rejected if "Missing TOOL dict constant" in (r.error or "")]
    real_rejects = [r for r in rejected if r not in stub_rejects]

    logger(f"Action discovery complete: {len(valid)} active, "
           f"{len(rejected)} rejected ({len(stub_rejects)} stubs, {len(real_rejects)} errors), {len(all_records)} total.")
    # The activity log is the user's conversation; only real failures surface there.
    if real_rejects:
        logger(f"{len(real_rejects)} action(s) failed to load — see the console.")
    return registry
