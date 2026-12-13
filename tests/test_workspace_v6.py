import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = [
    "index.html", "source.html", "status.html", "candidates.html",
    "history.html", "compare.html", "lineage.html", "export.html",
    "guide.html", "ecosystem.html", "download.html", "favorites.html",
]

class WorkspaceV6Tests(unittest.TestCase):
    def test_every_page_uses_shared_workspace_shell(self):
        for name in PAGES:
            html = (ROOT / name).read_text(encoding="utf-8")
            with self.subTest(page=name):
                self.assertIn('name="viewport"', html)
                self.assertIn("./assets/workspace-v6.css", html)
                self.assertIn("./assets/workspace-v6.js", html)

    def test_navigation_contains_all_major_product_areas(self):
        js = (ROOT / "assets/workspace-v6.js").read_text(encoding="utf-8")
        for label in ["工作台", "数据管理", "运行维护", "GKD 工具", "应用下载", "候选审核", "我的收藏"]:
            with self.subTest(label=label):
                self.assertIn(label, js)
        self.assertIn("workspace-menu-open", js)
        self.assertIn("Escape", js)

    def test_no_floating_bottom_navigation(self):
        css = (ROOT / "assets/workspace-v6.css").read_text(encoding="utf-8")
        self.assertIn(".mobile-dock,.hub-mobile-nav{display:none!important}", css)
        self.assertIn("@media(max-width:720px)", css)
        self.assertIn("prefers-reduced-motion:reduce", css)

    def test_legacy_pages_share_palette_and_no_longer_reserve_mobile_dock(self):
        css = (ROOT / "assets/workspace-v6.css").read_text(encoding="utf-8")
        self.assertIn("--line:var(--w-line)", css)
        self.assertIn("main>header>.nav", css)
        self.assertIn("padding-bottom:36px!important", css)
        js = (ROOT / "assets/workspace-v6.js").read_text(encoding="utf-8")
        self.assertIn("aria-controls", js)
        self.assertIn("document.body.style.overflow='hidden'", js)

    def test_download_center_uses_local_manifest_and_official_asset_urls(self):
        html = (ROOT / "download.html").read_text(encoding="utf-8")
        script = (ROOT / "assets/download.js").read_text(encoding="utf-8")
        manifest = json.loads((ROOT / "data/gkd-releases.json").read_text(encoding="utf-8"))
        self.assertIn("./assets/download.js", html)
        self.assertIn("./data/gkd-releases.json", script)
        self.assertEqual(manifest["schema"], "gkd-release-index.v1")
        self.assertTrue(manifest["releases"])
        stable = next(x for x in manifest["releases"] if not x["prerelease"] and not x["draft"])
        self.assertTrue(stable["assets"])
        for asset in stable["assets"]:
            self.assertTrue(asset["download_url"].startswith("https://github.com/gkd-kit/gkd/releases/download/"))
            self.assertTrue(asset["name"].lower().endswith(".apk"))
            self.assertTrue(asset.get("digest", "").startswith("sha256:"))

    def test_favorites_page_is_part_of_navigation_and_local_data_flow(self):
        html = (ROOT / "favorites.html").read_text(encoding="utf-8")
        nav = (ROOT / "assets/workspace-v6.js").read_text(encoding="utf-8")
        export = (ROOT / "assets/export-page.js").read_text(encoding="utf-8")\n        page_script = (ROOT / "assets/favorites-page.js").read_text(encoding="utf-8")
        store = (ROOT / "assets/favorites-store.js").read_text(encoding="utf-8")
        self.assertIn('favorites-page.js', html)\n        self.assertIn('GKDFavorites.read()', page_script)
        self.assertIn('gkd-hub-favorites', store)
        self.assertIn('favorites.html', nav)
        self.assertIn('GKDFavorites.mergeKnown', export)
        self.assertIn('gkd-hub-favorites.v1', export)

    def test_release_sync_script_is_present(self):
        script = (ROOT / "scripts/sync_gkd_releases.py").read_text(encoding="utf-8")
        workflow = (ROOT / ".github/workflows/sync-gkd-releases.yml").read_text(encoding="utf-8")
        self.assertIn("No releases received", script)
        self.assertIn("schedule:", workflow)
        self.assertIn("GITHUB_TOKEN", workflow)
        self.assertIn("per_page=100", script)
        self.assertIn("range(1, 11)", script)

if __name__ == "__main__":
    unittest.main()
