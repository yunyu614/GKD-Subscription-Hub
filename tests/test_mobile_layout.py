import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = ["index.html","candidates.html","source.html","status.html","history.html","guide.html","lineage.html","export.html","compare.html","ecosystem.html","download.html","favorites.html"]

class ProductRebuildTests(unittest.TestCase):
    def test_all_pages_use_shared_design_and_no_floating_dock(self):
        for name in PAGES:
            html=(ROOT/name).read_text(encoding="utf-8")
            with self.subTest(page=name):
                self.assertIn('name="viewport"',html)
                self.assertIn("./assets/workspace-v6.css",html)
                self.assertIn("./assets/workspace-v6.js",html)
                self.assertNotIn('aria-label="手机快捷导航"',html)

