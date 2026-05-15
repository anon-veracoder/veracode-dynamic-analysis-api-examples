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

    def test_dae_client_unsupported_operations_raise_error(self):
        """Verify unsupported operations raise NotImplementedError."""
        client = DAEClient(region="com", verbose=False)

        with self.assertRaises(NotImplementedError) as ctx:
            client.query_resource("scan", {"name": "test"})
        self.assertIn("DAE does not support", str(ctx.exception))
