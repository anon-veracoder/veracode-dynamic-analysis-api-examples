# tests/test_was_client.py
import unittest
from unittest.mock import patch, MagicMock
from was_client import WASClient

class TestWASClientInit(unittest.TestCase):
    def test_was_client_inherits_from_api_client(self):
        """Verify WASClient is an APIClient."""
        from veracode_api_client import APIClient
        self.assertTrue(issubclass(WASClient, APIClient))

    def test_was_client_com_region_detection(self):
        """Verify COM region detection for non-vera01 keys."""
        client = WASClient(region="com", verbose=False)
        self.assertEqual(client.api_base, "https://api.veracode.com/was/configservice/v1/")

    def test_was_client_eu_region_detection(self):
        """Verify EU region detection for vera01 keys."""
        client = WASClient(region="eu", verbose=False)
        self.assertEqual(client.api_base, "https://api.veracode.eu/was/configservice/v1/")
