import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_image_sitemap
import identity_ld

ROOT = Path(__file__).resolve().parent.parent
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9",
      "i": "http://www.google.com/schemas/sitemap-image/1.1"}


class ImageSitemapTest(unittest.TestCase):
    def test_committed_file_matches_builder(self):
        self.assertEqual((ROOT / "sitemap-images.xml").read_text(encoding="utf-8"),
                         build_image_sitemap.render())

    def test_points_at_official_photo(self):
        tree = ET.parse(ROOT / "sitemap-images.xml")
        locs = [u.find("s:loc", NS).text for u in tree.findall("s:url", NS)]
        self.assertIn("https://drmilladmikhail.com/about/", locs)
        images = {n.text for n in tree.findall(".//i:loc", NS)}
        self.assertEqual(images, {identity_ld.PHOTO["contentUrl"]})

    def test_robots_lists_it(self):
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("Sitemap: https://drmilladmikhail.com/sitemap-images.xml", robots)


if __name__ == "__main__":
    unittest.main()
