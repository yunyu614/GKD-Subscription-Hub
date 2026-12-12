from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import unittest
ROOT=Path(__file__).resolve().parents[1]
class VisualDesignTests(unittest.TestCase):
 def test_shared_stylesheet_and_download_entry(self):
  for p in ['index.html','status.html','candidates.html','guide.html','ecosystem.html']:
   self.assertIn('./assets/rebuild-v5.css',(ROOT/p).read_text(encoding='utf-8'))
  self.assertIn('./data/gkd-releases.json',(ROOT/'assets/gkd-release.js').read_text(encoding='utf-8'))
 def test_legacy_header_rule_is_a_valid_scoped_rule(self):
  css=(ROOT/'assets/rebuild-v5.css').read_text(encoding='utf-8')
  self.assertIn('.sitehead{background:#fff;border-bottom:1px solid var(--line);display:flex;align-items:center;position:sticky;top:0;z-index:20}',css)
  self.assertNotIn('}background:#fff;border-bottom:1px solid var(--line)',css)
 def test_download_filters_never_include_draft_releases(self):
  page=(ROOT/'download.html').read_text(encoding='utf-8')
  script=(ROOT/'assets/download.js').read_text(encoding='utf-8')
  self.assertIn('./assets/download.js',page)
  self.assertIn("releases.filter(r=>!r.draft&&(filter==='all'||(filter==='stable'?!r.prerelease:!!r.prerelease)))",script)
 def test_local_page_and_asset_references_resolve(self):
  class References(HTMLParser):
   def __init__(self):
    super().__init__(); self.values=[]
   def handle_starttag(self, tag, attrs):
    for key,value in attrs:
     if key in {"href","src"} and value: self.values.append(value)
  for page in ROOT.glob("*.html"):
   parser=References(); parser.feed(page.read_text(encoding="utf-8"))
   for value in parser.values:
    parsed=urlsplit(value)
    if parsed.scheme or parsed.netloc or not parsed.path or Path(parsed.path).name=="feed.xml": continue
    target=(ROOT/parsed.path).resolve()
    self.assertTrue(target.is_relative_to(ROOT), f"{page}: unsafe local reference {value}")
    self.assertTrue(target.exists(), f"{page}: missing local reference {value}")
 def test_shared_storage_and_clipboard_are_centralized(self):
  store=(ROOT/'assets/favorites-store.js').read_text(encoding='utf-8')
  clipboard=(ROOT/'assets/clipboard.js').read_text(encoding='utf-8')
  self.assertIn('mergeKnown',store)
  self.assertIn('QuotaExceeded',clipboard) if 'QuotaExceeded' in clipboard else self.assertIn('execCommand',clipboard)
  for page in ('index.html','source.html','favorites.html','export.html'):
   html=(ROOT/page).read_text(encoding='utf-8')
   self.assertIn('./assets/favorites-store.js',html)
   self.assertNotIn('localStorage.',html)
  for page in ('index.html','source.html','favorites.html'):
   self.assertIn('./assets/clipboard.js',(ROOT/page).read_text(encoding='utf-8'))
 def test_download_logic_is_an_external_asset(self):
  page=(ROOT/'download.html').read_text(encoding='utf-8')
  script=(ROOT/'assets/download.js').read_text(encoding='utf-8')
  self.assertIn('./assets/download.js',page)
  self.assertIn('isOfficialApk',script)
 def test_navigation_and_homepage_use_svg_icons(self):
  nav=(ROOT/'assets/workspace-v6.js').read_text(encoding='utf-8')
  home=(ROOT/'index.html').read_text(encoding='utf-8')
  self.assertIn('iconPaths',nav)
  self.assertIn('iconSvg(key)',nav)
  self.assertIn('<svg viewBox="0 0 24 24"',home)
 def test_workspace_has_keyboard_focus_indicators(self):
  css=(ROOT/'assets/workspace-v6.css').read_text(encoding='utf-8')
  self.assertIn(':focus-visible',css)
 def test_responsive_and_motion_preferences(self):
  css=(ROOT/'assets/rebuild-v5.css').read_text(encoding='utf-8')
  self.assertIn('@media(max-width:800px)',css)
  self.assertIn('@media(max-width:390px)',css)
  self.assertIn('@media(prefers-reduced-motion:reduce)',css)
if __name__=='__main__':unittest.main()
