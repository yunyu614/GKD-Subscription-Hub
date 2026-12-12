from pathlib import Path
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
  self.assertIn("releases.filter(r=>!r.draft&&(filter==='all'||(filter==='stable'?!r.prerelease:!!r.prerelease)))",page)
 def test_responsive_and_motion_preferences(self):
  css=(ROOT/'assets/rebuild-v5.css').read_text(encoding='utf-8')
  self.assertIn('@media(max-width:800px)',css)
  self.assertIn('@media(max-width:390px)',css)
  self.assertIn('@media(prefers-reduced-motion:reduce)',css)
if __name__=='__main__':unittest.main()
