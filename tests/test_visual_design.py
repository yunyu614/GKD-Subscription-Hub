from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

class VisualDesignTests(unittest.TestCase):
    def test_all_pages_load_visual_system(self):
        pages = list(ROOT.glob("*.html"))
        self.assertGreaterEqual(len(pages), 10)
        for page in pages:
            with self.subTest(page=page.name):
                html = page.read_text(encoding="utf-8")
                self.assertIn("./assets/visual-v4.css", html)

    def test_official_gkd_downloads_are_prominent(self):
        for name in ("index.html", "ecosystem.html"):
            html = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn('id="gkd-download-title"', html)
            self.assertIn("https://gkd.li/guide/", html)
            self.assertIn("https://github.com/gkd-kit/gkd/releases/latest", html)
            self.assertIn("https://play.google.com/store/apps/details?id=li.songe.gkd", html)
            self.assertIn("默认不", html)

    def test_visual_system_has_mobile_motion_and_accessibility(self):
        css = (ROOT / "assets/visual-v4.css").read_text(encoding="utf-8")
        self.assertIn("@media(max-width:760px)", css)
        self.assertIn("@media(max-width:380px)", css)
        self.assertIn("@media(prefers-reduced-motion:reduce)", css)
        self.assertIn("@keyframes hub-rise", css)
        self.assertIn("@keyframes hub-float", css)

if __name__ == "__main__":
    unittest.main()
