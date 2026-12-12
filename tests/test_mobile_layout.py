import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = ["index.html","candidates.html","source.html","status.html","history.html","guide.html","lineage.html","export.html","compare.html","ecosystem.html"]

class ProductRebuildTests(unittest.TestCase):
    def test_all_pages_use_shared_design_and_no_floating_dock(self):
        for name in PAGES:
            html=(ROOT/name).read_text(encoding="utf-8")
            with self.subTest(page=name):
                self.assertIn('name="viewport"',html)
                if name in {"index.html","status.html","candidates.html","guide.html","ecosystem.html"}:
                    self.assertIn("./assets/rebuild-v5.css",html)
                else:
                    self.assertIn("./assets/rebuild-v5.css",html)
                    self.assertIn("./assets/site-nav.js",html)
                self.assertNotIn('aria-label="手机快捷导航"',html)

    def test_no_fixed_bottom_navigation_in_new_design(self):
        css=(ROOT/"assets/rebuild-v5.css").read_text(encoding="utf-8")
        self.assertIn(".hub-mobile-nav,.mobile-dock{display:none!important}",css)
        self.assertIn("@media(max-width:800px)",css)
        self.assertIn("@media(max-width:390px)",css)

    def test_candidate_review_queue_is_auditable_and_not_a_ranked_card_wall(self):
        html=(ROOT/"candidates.html").read_text(encoding="utf-8")
        self.assertIn("查看审核理由与发现线索",html)
        self.assertIn("DISCOVERY / REVIEW QUEUE",html)
        self.assertIn("status/candidates.json",html)
        data=json.loads((ROOT/"status/candidates.json").read_text(encoding="utf-8"))
        self.assertEqual(len(data["candidates"]),93)
        self.assertTrue(all(x.get("audit_reason") for x in data["candidates"]))
        self.assertTrue(all(x.get("promotion_eligible") is False for x in data["candidates"]))

    def test_status_is_line_based_and_discloses_monitoring_limits(self):
        html=(ROOT/"status.html").read_text(encoding="utf-8")
        self.assertIn("MONITORING / LIVE INDEX",html)
        self.assertIn("HTTP HEAD",html)
        self.assertIn("展开线路明细",html)

    def test_official_apk_is_resolved_from_latest_release(self):
        html=(ROOT/"guide.html").read_text(encoding="utf-8")
        js=(ROOT/"assets/gkd-release.js").read_text(encoding="utf-8")
        self.assertIn("data-gkd-release",html)
        self.assertIn("api.github.com/repos/gkd-kit/gkd/releases/latest",js)
        self.assertIn("browser_download_url",js)
        self.assertIn("Google Play",html)
        self.assertIn("默认不内置第三方规则",html)

if __name__=="__main__":
    unittest.main()
