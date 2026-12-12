import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = [
    "index.html", "candidates.html", "source.html", "status.html",
    "history.html", "guide.html", "lineage.html", "export.html",
    "compare.html", "ecosystem.html",
]


class MobileLayoutTests(unittest.TestCase):
    def test_every_page_uses_mobile_first_stylesheet_and_viewport(self):
        for name in PAGES:
            with self.subTest(page=name):
                html = (ROOT / name).read_text(encoding="utf-8")
                self.assertIn('name="viewport"', html)
                self.assertIn("./assets/mobile-v3.css", html)
                self.assertIn('aria-label="手机快捷导航"', html)

    def test_mobile_styles_prevent_page_level_horizontal_overflow(self):
        css = (ROOT / "assets/mobile-v3.css").read_text(encoding="utf-8")
        self.assertIn("overflow-x:clip", css)
        self.assertIn(".quicknav{display:grid", css)
        self.assertIn(".hub-tablewrap{overflow:visible", css)
        self.assertIn(".compare-cards{display:grid!important", css)
        self.assertIn("grid-template-columns:repeat(5,minmax(0,1fr))", css)

    def test_candidate_audit_is_complete_and_never_auto_promotes(self):
        data = json.loads((ROOT / "status/candidates.json").read_text(encoding="utf-8"))
        rows = data["candidates"]
        audit = data["audit"]
        self.assertEqual(len(rows), audit["total_reviewed"])
        self.assertEqual(len(rows), 93)
        self.assertEqual(sum(audit["status_counts"].values()), len(rows))
        self.assertTrue(all(x.get("audit_reason") for x in rows))
        self.assertTrue(all(x.get("promotion_eligible") is False for x in rows))
        self.assertEqual(audit["promotion_count"], 0)


if __name__ == "__main__":
    unittest.main()
