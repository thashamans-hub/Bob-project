"""ActionRecord data model."""
from dataclasses import dataclass, field


@dataclass
class ActionRecord:
    """Record for an action module."""
    name: str
    file: str
    valid: bool = True
    error: str = None
