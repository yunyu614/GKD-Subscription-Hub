from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
class VisualDesignTests(unittest.TestCase):
 def test_shared_stylesheet_and_download_entry(self):
  for p in ['index.html','status.html','candidates.html','guide.html','ecosystem.html']:
   self.assertIn('./assets/rebuild-v5.css',(ROOT/p).read_text(encoding='utf-8'))
  self.assertIn('api.github.com/repos/gkd-kit/gkd/releases/latest',(ROOT/'assets/gkd-release.js').read_text(encoding='utf-8'))
 def test_responsive_and_motion_preferences(self):
  css=(ROOT/'assets/rebuild-v5.css').read_text(encoding='utf-8')
  self.assertIn('@media(max-width:800px)',css)
  self.assertIn('@media(max-width:390px)',css)
  self.assertIn('@media(prefers-reduced-motion:reduce)',css)
if __name__=='__main__':unittest.main()
