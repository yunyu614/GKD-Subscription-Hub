import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class GkdHubV2SiteTests(unittest.TestCase):
    def test_sources_and_status_sync(self):
        sources = json.loads((ROOT / "data/sources.json").read_text(encoding="utf-8"))
        status = json.loads((ROOT / "status/status.json").read_text(encoding="utf-8"))
        ids = [s["id"] for s in sources]
        st_ids = [r["id"] for r in status.get("results", [])]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(ids), set(st_ids))
        self.assertIn("aisouler-archive", ids)
        self.assertNotIn("aisouler-gkd", ids)
        self.assertNotIn("adpro-team", ids)
        self.assertNotIn("lisrain", ids)
        by_id = {s["id"]: s for s in sources}
        archive = by_id["aisouler-archive"]
        self.assertEqual(archive["status"], "restricted")
        self.assertFalse(archive.get("subscription_urls"))
        self.assertFalse(archive.get("repository"))
        for source_id in (
            "qingdian-gkd",
            "joj-boop-gkd-rules",
            "huang5307-custom-rules",
            "nishishuine-speed-x2",
            "xueheyunnd-gkd-sub",
            "rranbo-fanqie",
            "fengxuewu-auto-checkin",
        ):
            source = by_id[source_id]
            self.assertEqual(source["status"], "listed", source_id)
            self.assertTrue(source["subscription_urls"], source_id)
            self.assertEqual(source["verification_status"], "verified", source_id)
            self.assertEqual(source["recommendation_status"], "caution", source_id)

    def test_unified_v2_assets_and_redirects(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="assets/hub.css"', html)
        self.assertIn('src="assets/hub.js"', html)
        self.assertTrue((ROOT / "assets/hub.css").is_file())
        self.assertTrue((ROOT / "assets/hub.js").is_file())
        for page in ("download.html", "favorites.html", "compare.html", "guide.html", "status.html"):
            self.assertIn("index.html#", (ROOT / page).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
