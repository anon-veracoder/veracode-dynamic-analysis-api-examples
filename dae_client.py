# dae_client.py
from veracode_api_client import APIClient
from veracode_api_signing.plugin_requests import RequestsAuthPluginVeracodeHMAC
import requests
from typing import Dict, Any
import json
from urllib.parse import urlencode

class DAEClient(APIClient):
    """Veracode DAE API backend (dae/api/tcs-api/api/v1/)."""

    def __init__(self, region: str, verbose: bool = False):
        super().__init__(region, verbose)
        self.api_base = f"{self.api_base}dae/api/tcs-api/api/v1/"

    def _debug_print(self, message: str) -> None:
        """Print debug message if verbose mode enabled."""
        if self.verbose:
            print(message)

    def query_resource(self, resource_type: str, query_params: Dict[str, Any]) -> Dict[str, Any]:
        """Query resource by name. Supports targets."""
        if resource_type == "target":
            endpoint = "targets"
            path = f"{self.api_base}{endpoint}"

            query_string = urlencode(query_params) if query_params else ""
            full_path = f"{path}?{query_string}" if query_string else path

            self._debug_print(f"GET {full_path}")
            response = requests.get(full_path, auth=RequestsAuthPluginVeracodeHMAC(), headers=self.headers)

            if not response.ok:
                raise RuntimeError(f"DAE query failed: {response.status_code} {response.text}")

            data = response.json()
            self._debug_print(f"Response: {json.dumps(data)}")
            return data

        if resource_type in ("scan", "application"):
            raise NotImplementedError(
                f"DAE does not support direct {resource_type} queries by name. "
                f"Use target-based discovery instead via targets endpoint."
            )
        raise ValueError(f"Unknown resource type for DAE: {resource_type}")

    def create_resource(self, resource_type: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Create new resource. DAE supports: target, analysis_profile."""
        if resource_type == "scan":
            # In DAE, scans are represented as analysis_run
            endpoint = "analysis_profiles"
        elif resource_type == "target":
            endpoint = "targets"
        else:
            raise ValueError(f"Unknown resource type for DAE: {resource_type}")

        path = f"{self.api_base}{endpoint}"
        self._debug_print(f"POST {path}")
        self._debug_print(f"Body: {json.dumps(payload)}")

        response = requests.post(path, auth=RequestsAuthPluginVeracodeHMAC(), headers=self.headers, json=payload)

        if not response.ok:
            raise RuntimeError(f"DAE create failed: {response.status_code} {response.text}")

        return response.json()

    def update_resource(self, resource_type: str, resource_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Update resource."""
        if resource_type == "scan":
            endpoint = f"analysis_profiles/{resource_id}"
        elif resource_type == "target":
            endpoint = f"targets/{resource_id}"
        else:
            raise ValueError(f"Cannot update resource type in DAE: {resource_type}")

        path = f"{self.api_base}{endpoint}"
        self._debug_print(f"PATCH {path}")
        self._debug_print(f"Body: {json.dumps(payload)}")

        response = requests.patch(path, auth=RequestsAuthPluginVeracodeHMAC(), headers=self.headers, json=payload)

        if not response.ok:
            raise RuntimeError(f"DAE update failed: {response.status_code} {response.text}")

        return response.json()

    def delete_resource(self, resource_type: str, resource_id: str) -> None:
        """Delete resource."""
        if resource_type == "scan":
            endpoint = f"analysis_profiles/{resource_id}"
        elif resource_type == "target":
            endpoint = f"targets/{resource_id}"
        else:
            raise ValueError(f"Cannot delete resource type in DAE: {resource_type}")

        path = f"{self.api_base}{endpoint}"
        self._debug_print(f"DELETE {path}")

        response = requests.delete(path, auth=RequestsAuthPluginVeracodeHMAC(), headers=self.headers)

        if not response.ok:
            raise RuntimeError(f"DAE delete failed: {response.status_code} {response.text}")

    def list_variables(self) -> list:
        """List all account-level scanner variables."""
        path = f"{self.api_base}scanner_variables"
        self._debug_print(f"GET {path}")

        response = requests.get(path, auth=RequestsAuthPluginVeracodeHMAC(), headers=self.headers)

        if not response.ok:
            raise RuntimeError(f"DAE list variables failed: {response.status_code} {response.text}")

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
            raise RuntimeError(f"DAE set variable failed: {response.status_code} {response.text}")

        return response.json()

    def delete_variable(self, variable_id: str) -> None:
        """Delete scanner variable by ID."""
        path = f"{self.api_base}scanner_variables/{variable_id}"
        self._debug_print(f"DELETE {path}")

        response = requests.delete(path, auth=RequestsAuthPluginVeracodeHMAC(), headers=self.headers)

        if not response.ok:
            raise RuntimeError(f"DAE delete variable failed: {response.status_code} {response.text}")

    def start_analysis_run(self, target_id: str, schedule: Dict[str, Any]) -> Dict[str, Any]:
        """Start an analysis run on a target."""
        endpoint = "analysis_run"
        path = f"{self.api_base}{endpoint}"

        payload = {
            "id": target_id,
            "schedule": schedule
        }

        self._debug_print(f"POST {path}")
        self._debug_print(f"Body: {json.dumps(payload)}")

        response = requests.post(path, auth=RequestsAuthPluginVeracodeHMAC(), headers=self.headers, json=payload)

        if not response.ok:
            raise RuntimeError(f"DAE analysis run failed: {response.status_code} {response.text}")

        return response.json()
