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

    def test_legacy_css_bundle_preserves_original_cascade_order(self):
        bundle = (ROOT / "assets/legacy-compat-v10.css").read_text(encoding="utf-8")
        expected = "/* Legacy compatibility bundle v10.\n * Exact concatenation in original cascade order; do not reorder until visual regressions are covered.\n */\n\n"
        for name in ["hub-v2.css", "mobile-v3.css", "visual-v4.css", "rebuild-v5.css"]:
            source = (ROOT / "assets" / name).read_text(encoding="utf-8").strip()
            expected += f"/* ===== assets/{name} ===== */\n{source}\n\n"
        self.assertEqual(bundle, expected)

    def test_legacy_pages_load_one_compatibility_bundle(self):
        for name in ["source.html", "history.html", "compare.html", "export.html", "lineage.html"]:
            html = (ROOT / name).read_text(encoding="utf-8")
            with self.subTest(page=name):
                self.assertEqual(html.count("./assets/legacy-compat-v10.css"), 1)
                for old in ["hub-v2.css", "mobile-v3.css", "visual-v4.css", "rebuild-v5.css"]:
                    self.assertNotIn(f"./assets/{old}", html)

    def test_page_markup_has_no_inline_style_attributes(self):
        for name in PAGES:
            html = (ROOT / name).read_text(encoding="utf-8")
            with self.subTest(page=name):
                self.assertNotRegex(html, r"\sstyle=['\\\"]")

    def test_responsive_page_layouts_are_defined_in_shared_stylesheet(self):
        css = (ROOT / "assets/workspace-v6.css").read_text(encoding="utf-8")
        for selector in [".compare-toolbar", ".lineage-toolbar", ".export-file-input", ".export-note", ".download-guide-link"]:
            with self.subTest(selector=selector):
                self.assertIn(selector, css)
        self.assertIn("@media(max-width:720px)", css)
        self.assertIn("body:has(.workspace-topbar) .compare-toolbar,body:has(.workspace-topbar) .lineage-toolbar{grid-template-columns:minmax(0,1fr)!important}", css)

    def test_legacy_cascade_order_is_preserved(self):
        for name in ["source.html", "history.html", "compare.html", "export.html", "lineage.html"]:
            html = (ROOT / name).read_text(encoding="utf-8")
            with self.subTest(page=name):
                bundle = html.index("./assets/legacy-compat-v10.css")
                workspace = html.index("./assets/workspace-v6.css")
                self.assertLess(bundle, workspace)
                if name == "source.html":
                    self.assertLess(html.index("./assets/source-page.css"), bundle)
                if name == "history.html":
                    self.assertLess(html.index("./assets/history-page.css"), bundle)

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


    def test_mobile_brand_title_uses_readable_responsive_type(self):
        css = (ROOT / "assets/workspace-v6.css").read_text(encoding="utf-8")
        self.assertIn("font-size:clamp(14px,3.8vw,16px)", css)
        self.assertIn("font-size:14px", css)
        self.assertIn(".workspace-brand .brand-name", css)

    def test_star_guide_is_available_sitewide_and_home_card_is_dismissible(self):
        js = (ROOT / "assets/workspace-v6.js").read_text(encoding="utf-8")
        css = (ROOT / "assets/workspace-v6.css").read_text(encoding="utf-8")
        self.assertIn("data-star-cta", js)
        self.assertIn("gkd-hub-star-guide-dismissed-v1", js)
        self.assertIn("star-guide-card", js)
        self.assertIn(".workspace-star-cta", css)
        self.assertIn("@media(max-width:720px)", css)
        for name in PAGES:
            html = (ROOT / name).read_text(encoding="utf-8")
            with self.subTest(page=name):
                self.assertIn('./assets/workspace-v6.js', html)
        home = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('class="dashboard-stats"', home)
