import functools
import threading
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PAGES = [
    "index.html", "status.html", "candidates.html", "source.html",
    "history.html", "compare.html", "lineage.html", "export.html",
    "guide.html", "ecosystem.html", "download.html", "favorites.html",
]

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass

class BrowserSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = functools.partial(QuietHandler, directory=str(ROOT))
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.server.shutdown()
        cls.thread.join(timeout=2)

    def test_all_pages_render_without_horizontal_page_overflow(self):
        for width in (390, 768, 1440):
            page = self.browser.new_page(viewport={"width": width, "height": 900})
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            for path in PAGES:
                response = page.goto(f"{self.base}/{path}", wait_until="networkidle")
                self.assertIsNotNone(response, path)
                self.assertEqual(response.status, 200, path)
                page.wait_for_timeout(100)
                overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
                self.assertFalse(overflow, f"{path} overflows at {width}px")
            self.assertEqual(errors, [])
            page.close()

    def test_mobile_drawer_opens_and_closes(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/index.html", wait_until="networkidle")
        button = page.locator(".workspace-menu-button")
        button.click()
        self.assertEqual(button.get_attribute("aria-expanded"), "true")
        self.assertTrue(page.locator("body").evaluate("el => el.classList.contains('workspace-menu-open')"))
        page.keyboard.press("Escape")
        self.assertEqual(button.get_attribute("aria-expanded"), "false")
        button.click()
        page.locator(".workspace-overlay").click(position={"x": 350, "y": 400})
        self.assertEqual(button.get_attribute("aria-expanded"), "false")
        page.close()

    def test_source_detail_favorite_is_explicit(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/index.html", wait_until="networkidle")
        source_id = page.locator("[data-fav]").first.get_attribute("data-fav")
        page.goto(f"{self.base}/source.html?id={source_id}", wait_until="networkidle")
        button = page.locator("#favoriteToggle")
        self.assertEqual(button.get_attribute("aria-pressed"), "false")
        stored = page.evaluate("JSON.parse(localStorage.getItem('gkd-hub-favorites') || '[]')")
        self.assertNotIn(source_id, stored)
        button.click()
        self.assertEqual(button.get_attribute("aria-pressed"), "true")
        page.close()

    def test_favorites_can_be_added_listed_and_removed(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/index.html", wait_until="networkidle")
        favorite = page.locator("[data-fav]").first
        source_id = favorite.get_attribute("data-fav")
        favorite.click()
        stored = page.evaluate("JSON.parse(localStorage.getItem('gkd-hub-favorites') || '[]')")
        self.assertIn(source_id, stored)
        page.goto(f"{self.base}/favorites.html", wait_until="networkidle")
        self.assertEqual(page.locator(".fav-row").count(), 1)
        page.locator("[data-remove]").click()
        self.assertEqual(page.locator(".fav-row").count(), 0)
        page.close()

    def test_download_center_displays_official_apk_links(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/download.html", wait_until="networkidle")
        self.assertIn("v1.13.2", page.locator("#syncInfo").inner_text())
        links = page.locator(".asset-download")
        self.assertGreater(links.count(), 0)
        self.assertTrue(links.first.get_attribute("href").startswith("https://github.com/gkd-kit/gkd/releases/download/"))
        page.close()

    def test_homepage_quick_download_stays_a_direct_asset_link(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/index.html", wait_until="networkidle")
        apk = page.locator("[data-gkd-release] [data-apk]")
        self.assertTrue(apk.is_visible())
        self.assertTrue(apk.get_attribute("href").startswith("https://github.com/gkd-kit/gkd/releases/download/"))
        page.close()

if __name__ == "__main__":
    unittest.main()
