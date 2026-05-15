# tests/test_api_client.py
import unittest
from abc import ABC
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
