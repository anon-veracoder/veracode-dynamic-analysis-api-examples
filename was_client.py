# was_client.py
from veracode_api_client import APIClient
from veracode_api_signing.plugin_requests import RequestsAuthPluginVeracodeHMAC
import requests
from typing import Dict, Any, Optional
import json

class WASClient(APIClient):
    """Veracode WAS API backend (was/configservice/v1/)."""

    def __init__(self, region: str, verbose: bool = False):
        super().__init__(region, verbose)
        self.api_base = f"{self.api_base}was/configservice/v1/"

    def _debug_print(self, message: str) -> None:
        """Print debug message if verbose mode enabled."""
        if self.verbose:
            print(message)

    def query_resource(self, resource_type: str, query_params: Dict[str, Any]) -> Dict[str, Any]:
        """Query resource by name. Supports: 'scan', 'application'."""
        if resource_type == "scan":
            endpoint = "analyses"
        elif resource_type == "application":
            endpoint = "platform_applications"
        else:
            raise ValueError(f"Unknown resource type: {resource_type}")

        query_string = "&".join([f"{k}={v}" for k, v in query_params.items()])
        path = f"{self.api_base}{endpoint}?{query_string}"

        self._debug_print(f"GET {path}")
        response = requests.get(path, auth=RequestsAuthPluginVeracodeHMAC(), headers=self.headers)

        if not response.ok:
            raise RuntimeError(f"WAS query failed: {response.status_code} {response.text}")

        return response.json()

    def create_resource(self, resource_type: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Create new resource."""
        if resource_type == "scan":
            endpoint = "analyses"
        elif resource_type == "application":
            endpoint = "platform_applications"
        else:
            raise ValueError(f"Unknown resource type: {resource_type}")

        path = f"{self.api_base}{endpoint}"
        self._debug_print(f"POST {path}")
        self._debug_print(f"Body: {json.dumps(payload)}")

        response = requests.post(path, auth=RequestsAuthPluginVeracodeHMAC(), headers=self.headers, json=payload)

        if not response.ok:
            raise RuntimeError(f"WAS create failed: {response.status_code} {response.text}")

        return response.json()

    def update_resource(self, resource_type: str, resource_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Update resource via PATCH."""
        if resource_type == "scan":
            endpoint = f"analyses/{resource_id}?method=PATCH"
        else:
            raise ValueError(f"Cannot update resource type: {resource_type}")

        path = f"{self.api_base}{endpoint}"
        self._debug_print(f"PUT {path}")
        self._debug_print(f"Body: {json.dumps(payload)}")

        response = requests.put(path, auth=RequestsAuthPluginVeracodeHMAC(), headers=self.headers, json=payload)

        if response.status_code not in [200, 204]:
            raise RuntimeError(f"WAS update failed: {response.status_code} {response.text}")

        return {"status": "success", "code": response.status_code}

    def delete_resource(self, resource_type: str, resource_id: str) -> None:
        """Delete resource."""
        if resource_type == "scan":
            endpoint = f"analyses/{resource_id}"
        else:
            raise ValueError(f"Cannot delete resource type: {resource_type}")

        path = f"{self.api_base}{endpoint}"
        self._debug_print(f"DELETE {path}")

        response = requests.delete(path, auth=RequestsAuthPluginVeracodeHMAC(), headers=self.headers)

        if not response.ok:
            raise RuntimeError(f"WAS delete failed: {response.status_code} {response.text}")

    def list_variables(self) -> list:
        """List all account-level scanner variables."""
        path = f"{self.api_base}scanner_variables"
        self._debug_print(f"GET {path}")

        response = requests.get(path, auth=RequestsAuthPluginVeracodeHMAC(), headers=self.headers)

        if not response.ok:
            raise RuntimeError(f"WAS list variables failed: {response.status_code} {response.text}")

        data = response.json()
        variables = data.get("_embedded", {}).get("scanner_variables", [])
        return variables

    def set_variable(self, key: str, value: str) -> Dict[str, Any]:
        """Create/update scanner variable."""
        path = f"{self.api_base}scanner_variables"
        payload = {
            "description": "Created by Python script",
            "reference_key": key,
            "value": value
        }

        self._debug_print(f"POST {path}")
        self._debug_print(f"Body: {json.dumps(payload)}")

        response = requests.post(path, auth=RequestsAuthPluginVeracodeHMAC(), headers=self.headers, json=payload)

        if not response.ok:
            raise RuntimeError(f"WAS set variable failed: {response.status_code} {response.text}")

        return response.json()

    def delete_variable(self, variable_id: str) -> None:
        """Delete scanner variable by ID."""
        path = f"{self.api_base}scanner_variables/{variable_id}"
        self._debug_print(f"DELETE {path}")

        response = requests.delete(path, auth=RequestsAuthPluginVeracodeHMAC(), headers=self.headers)

        if not response.ok:
            raise RuntimeError(f"WAS delete variable failed: {response.status_code} {response.text}")
