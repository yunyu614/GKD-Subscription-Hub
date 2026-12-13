import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = ["index.html","candidates.html","source.html","status.html","history.html","guide.html","lineage.html","export.html","compare.html","ecosystem.html","download.html","favorites.html"]


class ProductRebuildTests(unittest.TestCase):
    def test_all_pages_use_shared_design_and_no_floating_dock(self):
        for name in PAGES:
            html = (ROOT / name).read_text(encoding="utf-8")
            with self.subTest(page=name):
                self.assertIn('name="viewport"', html)
                self.assertIn("./assets/workspace-v6.css", html)
                self.assertIn("./assets/workspace-v6.js", html)
                self.assertNotIn('aria-label="手机快捷导航"', html)

    def test_page_logic_and_styles_are_external_assets(self):
        for name in PAGES:
            html = (ROOT / name).read_text(encoding="utf-8")
            with self.subTest(page=name):
                inline_scripts = [
                    body for attrs, body in re.findall(
                        r"<script\b([^>]*)>([\s\S]*?)</script\s*>", html, re.I
                    )
                    if "src=" not in attrs.lower() and body.strip()
                ]
                self.assertEqual(inline_scripts, [], "page contains inline JavaScript")
                self.assertNotRegex(html, r"<style\b")
                asset = "download.js" if name == "download.html" else name.removesuffix(".html") + "-page.js"
                page_script = '<script src="./assets/' + asset + '"></script>'
                self.assertEqual(html.count(page_script), 1)

    def test_local_script_and_stylesheet_references_exist(self):
        for name in PAGES:
            html = (ROOT / name).read_text(encoding="utf-8")
            refs = re.findall(r"<script\b[^>]*\bsrc=['\"]([^'\"]+)['\"]", html, re.I)
            refs += re.findall(
                r"<link\b(?=[^>]*\brel=['\"]stylesheet['\"])[^>]*\bhref=['\"]([^'\"]+)['\"]",
                html,
                re.I,
            )
            for ref in refs:
                if ref.startswith(("./", "../")) and not ref.startswith(("//",)):
                    path = (ROOT / name).parent / ref
                    with self.subTest(page=name, asset=ref):
                        self.assertTrue(path.resolve().is_file(), f"missing local asset: {ref}")
