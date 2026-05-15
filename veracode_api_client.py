# veracode_api_client.py
from abc import ABC, abstractmethod
import requests
from typing import Dict, Any
from veracode_api_signing.credentials import get_credentials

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

    def _debug_print(self, message: str) -> None:
        """Print debug message if verbose mode enabled."""
        if self.verbose:
            print(message)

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


def get_region_from_credentials() -> str:
    """Detect region (eu or com) from API key prefix."""
    api_key_id, _ = get_credentials()
    if api_key_id.startswith("vera01"):
        return "eu"
    return "com"


def get_api_client(api_type: str, region: str = None, verbose: bool = False) -> APIClient:
    """Factory function to get appropriate API client.

    Args:
        api_type: "was" or "dae"
        region: "com" or "eu" (if None, auto-detect from credentials)
        verbose: Enable debug output

    Returns:
        APIClient instance

    Raises:
        ValueError: If api_type is unknown
    """
    if region is None:
        region = get_region_from_credentials()

    api_type_lower = api_type.lower()

    if api_type_lower == "was":
        from was_client import WASClient
        return WASClient(region, verbose)
    elif api_type_lower == "dae":
        from dae_client import DAEClient
        return DAEClient(region, verbose)
    else:
        raise ValueError(f"Unknown API type: {api_type}. Must be 'was' or 'dae'.")
