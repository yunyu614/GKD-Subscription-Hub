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
        self.assertIn("aisouler-gkd", ids)
        self.assertNotIn("adpro-team", ids)
        self.assertNotIn("lisrain", ids)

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
