"""Cross-page integrity checks for local navigation and document structure."""
import re
import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1]


class PageInspector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.append(attrs["id"])
        if tag.lower() == "a" and attrs.get("href"):
            self.links.append(attrs)


class SiteIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = sorted(ROOT.glob("*.html"))
        cls.inspected = {}
        for page in cls.pages:
            parser = PageInspector()
            parser.feed(page.read_text(encoding="utf-8"))
            cls.inspected[page.resolve()] = parser

    def test_html_ids_are_unique_within_each_page(self):
        for page, parser in self.inspected.items():
            duplicates = sorted(
                value for value, count in Counter(parser.ids).items() if count > 1
            )
            with self.subTest(page=page.name):
                self.assertEqual(duplicates, [], f"duplicate IDs: {duplicates}")

    def test_internal_links_and_fragment_targets_resolve(self):
        generated = {"feed.xml"}
        for page, parser in self.inspected.items():
            for attrs in parser.links:
                href = attrs["href"].strip()
                parsed = urlsplit(href)
                if parsed.scheme or parsed.netloc or href.startswith("//"):
                    continue
                raw_path = unquote(parsed.path)
                if Path(raw_path).as_posix().removeprefix("./") in generated:
                    continue
                target = (page.parent / raw_path).resolve() if raw_path else page
                with self.subTest(page=page.name, href=href):
                    self.assertTrue(
                        target.is_relative_to(ROOT),
                        f"internal link escapes repository: {href}",
                    )
                    if target.is_dir():
                        target = target / "index.html"
                    self.assertTrue(target.is_file(), f"missing local target: {href}")
                    if parsed.fragment and target.suffix.lower() == ".html":
                        target_parser = self.inspected.get(target)
                        if target_parser is None:
                            target_parser = PageInspector()
                            target_parser.feed(target.read_text(encoding="utf-8"))
                        self.assertIn(
                            unquote(parsed.fragment),
                            target_parser.ids,
                            f"missing fragment target: {href}",
                        )

    def test_external_new_tab_links_are_protected(self):
        for page in self.pages:
            html = page.read_text(encoding="utf-8")
            for match in re.finditer(r"<a\b([^>]*)>", html, re.I):
                attrs = match.group(1)
                if not re.search(r"\btarget\s*=\s*['\"]_blank['\"]", attrs, re.I):
                    continue
                rel = re.search(r"\brel\s*=\s*['\"]([^'\"]*)['\"]", attrs, re.I)
                tokens = set(rel.group(1).lower().split()) if rel else set()
                with self.subTest(page=page.name, anchor=attrs[:100]):
                    self.assertIn("noopener", tokens)


if __name__ == "__main__":
    unittest.main()
