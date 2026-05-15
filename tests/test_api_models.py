# tests/test_api_models.py
import unittest
from dataclasses import asdict
from api_models import ScanResource, ApplicationResource, VariableResource

class TestScanResource(unittest.TestCase):
    def test_scan_resource_creation(self):
        scan = ScanResource(
            resource_id="scan-123",
            name="My Scan",
            status="PENDING"
        )
        self.assertEqual(scan.resource_id, "scan-123")
        self.assertEqual(scan.name, "My Scan")
        self.assertEqual(scan.status, "PENDING")

    def test_scan_resource_asdict(self):
        scan = ScanResource(
            resource_id="scan-123",
            name="My Scan",
            status="PENDING"
        )
        data = asdict(scan)
        self.assertIsInstance(data, dict)
        self.assertEqual(data['resource_id'], "scan-123")

class TestApplicationResource(unittest.TestCase):
    def test_app_resource_creation(self):
        app = ApplicationResource(
            resource_id="app-456",
            name="MyApp",
            uuid="uuid-789"
        )
        self.assertEqual(app.resource_id, "app-456")
        self.assertEqual(app.name, "MyApp")

class TestVariableResource(unittest.TestCase):
    def test_variable_resource_creation(self):
        var = VariableResource(
            resource_id="var-001",
            key="PASSWORD",
            value="secret123"
        )
        self.assertEqual(var.key, "PASSWORD")
        self.assertEqual(var.value, "secret123")
