# veracode_api_client.py
from abc import ABC, abstractmethod
import requests
from typing import Dict, Any

class APIClient(ABC):
    """Abstract base class for API backends."""

    def __init__(self, region: str, verbose: bool = False):
        self.region = region
        self.verbose = verbose
        self.api_base = self._get_api_base()
        self.headers = {
            "User-Agent": "Dynamic Analysis API Example Client",
            "Content-Type": "application/json"
        }

    def _get_api_base(self) -> str:
        """Return API base URL based on region."""
        if self.region.lower() == "eu":
            return "https://api.veracode.eu/"
        return "https://api.veracode.com/"

    @abstractmethod
    def query_resource(self, resource_type: str, query_params: Dict[str, Any]) -> Dict[str, Any]:
        """Query resource by name/ID. Returns response dict."""
        pass

    @abstractmethod
    def create_resource(self, resource_type: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Create new resource. Returns created resource."""
        pass

    @abstractmethod
    def update_resource(self, resource_type: str, resource_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Update resource. Returns updated resource."""
        pass

    @abstractmethod
    def delete_resource(self, resource_type: str, resource_id: str) -> None:
        """Delete resource."""
        pass

    @abstractmethod
    def list_variables(self) -> list:
        """List all account-level scanner variables."""
        pass

    @abstractmethod
    def set_variable(self, key: str, value: str) -> Dict[str, Any]:
        """Create/update scanner variable."""
        pass

    @abstractmethod
    def delete_variable(self, variable_id: str) -> None:
        """Delete scanner variable by ID."""
        pass
