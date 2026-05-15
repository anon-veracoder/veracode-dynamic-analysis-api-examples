# tests/test_api_client.py
import unittest
from abc import ABC
from unittest.mock import patch
from veracode_api_client import APIClient

class TestAPIClient(unittest.TestCase):
    def test_api_client_is_abstract(self):
        """Verify APIClient cannot be instantiated directly."""
        with self.assertRaises(TypeError):
            APIClient("com", verbose=False)

    def test_api_client_has_required_methods(self):
        """Verify APIClient defines all required abstract methods."""
        required_methods = [
            'query_resource',
            'create_resource',
            'update_resource',
            'delete_resource',
            'list_variables',
            'set_variable',
            'delete_variable'
        ]
        for method in required_methods:
            self.assertTrue(hasattr(APIClient, method))


class TestAPIClientFactory(unittest.TestCase):
    def test_factory_returns_was_client(self):
        """Verify factory returns WASClient for 'was'."""
        from veracode_api_client import get_api_client
        from was_client import WASClient

        client = get_api_client("was", "com", verbose=False)
        self.assertIsInstance(client, WASClient)

    def test_factory_returns_dae_client(self):
        """Verify factory returns DAEClient for 'dae'."""
        from veracode_api_client import get_api_client
        from dae_client import DAEClient

        client = get_api_client("dae", "com", verbose=False)
        self.assertIsInstance(client, DAEClient)

    def test_factory_raises_on_unknown_api_type(self):
        """Verify factory raises on unknown API type."""
        from veracode_api_client import get_api_client

        with self.assertRaises(ValueError) as ctx:
            get_api_client("unknown", "com")
        self.assertIn("Unknown API type", str(ctx.exception))

class TestRegionDetection(unittest.TestCase):
    @patch('veracode_api_client.get_credentials')
    def test_get_region_detects_eu_from_vera01_prefix(self, mock_creds):
        """Verify region detection from API key."""
        from veracode_api_client import get_region_from_credentials

        mock_creds.return_value = ("vera01abcxyz", "secret")
        region = get_region_from_credentials()
        self.assertEqual(region, "eu")

    @patch('veracode_api_client.get_credentials')
    def test_get_region_detects_com_from_standard_prefix(self, mock_creds):
        """Verify region detection for non-EU keys."""
        from veracode_api_client import get_region_from_credentials

        mock_creds.return_value = ("abc123xyz", "secret")
        region = get_region_from_credentials()
        self.assertEqual(region, "com")
