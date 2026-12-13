import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "validate_data.py"
spec = importlib.util.spec_from_file_location("validate_data", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ValidationTests(unittest.TestCase):
    def test_repository_pattern(self):
        self.assertTrue(module.REPO_RE.match("https://github.com/example/repo"))
        self.assertFalse(module.REPO_RE.match("http://github.com/example/repo"))
        self.assertFalse(module.REPO_RE.match("https://example.com/repo"))

    def test_public_links_require_https_host_and_no_credentials(self):
        for value in (
            "https://example.com/path",
            "https://raw.githubusercontent.com/user/repo/main/file.json5",
        ):
            self.assertTrue(module.is_public_https_url(value), value)
        for value in (
            "javascript:alert(1)",
            "http://example.com/path",
            "https:///missing-host",
            "https://user:pass@example.com/path",
            "not a URL",
            None,
            123,
        ):
            self.assertFalse(module.is_public_https_url(value), repr(value))

    def test_publication_exclusion_set(self):
        self.assertIn("aoguai/subscription", module.HIDDEN_PUBLICATION_EXCLUSIONS)
        self.assertIn("cjy0812/ling033_gkd_rules", module.HIDDEN_PUBLICATION_EXCLUSIONS)

    def test_real_repository_data(self):
        errors, warnings = module.validate()
        self.assertEqual(errors, [], "\n".join(errors))


if __name__ == "__main__":
    unittest.main()
