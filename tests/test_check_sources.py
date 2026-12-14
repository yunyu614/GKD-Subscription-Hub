import importlib.util
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_sources.py"
spec = importlib.util.spec_from_file_location("check_sources", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class EndpointMethodTests(unittest.TestCase):
    def test_availability_check_uses_head_only(self):
        response = MagicMock()
        response.__enter__.return_value.status = 200
        response.__enter__.return_value.geturl.return_value = "https://example.com/subscription"
        response.__enter__.return_value.headers = {"Content-Type": "application/json"}
        with patch.object(module, "urlopen", return_value=response) as mocked:
            result = module.check("https://example.com/subscription")
        request = mocked.call_args.args[0]
        self.assertEqual(request.get_method(), "HEAD")
        self.assertEqual(result["method"], "HEAD")
        self.assertTrue(result["ok"])

    def test_head_unsupported_is_unknown_without_get_fallback(self):
        error = HTTPError("https://example.com/subscription", 405, "Method Not Allowed", {}, None)
        with patch.object(module, "urlopen", side_effect=error) as mocked:
            result = module.check("https://example.com/subscription")
        request = mocked.call_args.args[0]
        self.assertEqual(request.get_method(), "HEAD")
        self.assertEqual(mocked.call_count, 1)
        self.assertEqual(result["availability"], "unknown")
        self.assertFalse(result["ok"])

    def test_endpoint_metadata_check_uses_head_only(self):
        response = MagicMock()
        response.__enter__.return_value.status = 200
        response.__enter__.return_value.headers = {
            "ETag": '"abc"',
            "Last-Modified": "Mon, 01 Dec 2026 00:00:00 GMT",
            "Content-Length": "1234",
        }
        with patch.object(module, "urlopen", return_value=response) as mocked:
            result = module.check_endpoint_metadata("https://example.com/subscription")
        request = mocked.call_args.args[0]
        self.assertEqual(request.get_method(), "HEAD")
        self.assertTrue(result["ok"])
        self.assertEqual(result["change_state"], "baseline")


if __name__ == "__main__":
    unittest.main()
