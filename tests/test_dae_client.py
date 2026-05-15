# tests/test_dae_client.py
import unittest
from unittest.mock import patch, MagicMock
from dae_client import DAEClient

class TestDAEClientInit(unittest.TestCase):
    def test_dae_client_inherits_from_api_client(self):
        """Verify DAEClient is an APIClient."""
        from veracode_api_client import APIClient
        self.assertTrue(issubclass(DAEClient, APIClient))

    def test_dae_client_com_region(self):
        """Verify COM region for DAE."""
        client = DAEClient(region="com", verbose=False)
        self.assertEqual(client.api_base, "https://api.veracode.com/dae/api/tcs-api/api/v1/")

    def test_dae_client_eu_region(self):
        """Verify EU region for DAE."""
        client = DAEClient(region="eu", verbose=False)
        self.assertEqual(client.api_base, "https://api.veracode.eu/dae/api/tcs-api/api/v1/")

    @patch('dae_client.requests.get')
    def test_dae_client_query_target_by_name(self, mock_get):
        """Verify DAE client can query targets by name."""
        mock_response = MagicMock()
        mock_response.ok = True
        mock_response.json.return_value = {
            "_embedded": {
                "targets": [
                    {"id": "abc123", "name": "dvwa-demo-full"}
                ]
            }
        }
        mock_get.return_value = mock_response

        client = DAEClient(region="com", verbose=False)
        result = client.query_resource("target", {"name": "dvwa-demo-full"})

        mock_get.assert_called_once()
        call_args = mock_get.call_args
        self.assertIn("targets?name=dvwa-demo-full", call_args[0][0])
        self.assertEqual(result["_embedded"]["targets"][0]["name"], "dvwa-demo-full")

    def test_dae_client_query_scan_raises_error(self):
        """Verify querying scans raises NotImplementedError."""
        client = DAEClient(region="com", verbose=False)

        with self.assertRaises(NotImplementedError) as ctx:
            client.query_resource("scan", {"name": "test"})
        self.assertIn("DAE does not support", str(ctx.exception))
