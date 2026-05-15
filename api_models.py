# api_models.py
from dataclasses import dataclass
from typing import Optional

@dataclass
class ScanResource:
    """Normalized scan/analysis representation."""
    resource_id: str
    name: str
    status: Optional[str] = None

@dataclass
class ApplicationResource:
    """Normalized application representation."""
    resource_id: str
    name: str
    uuid: Optional[str] = None

@dataclass
class VariableResource:
    """Normalized scanner variable representation."""
    resource_id: str
    key: str
    value: str
