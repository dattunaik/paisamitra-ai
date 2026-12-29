from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1] / "frontend"


class WorkspaceAssets(unittest.TestCase):
    def test_navigation_assets(self):
        for page in ("index", "studio", "sandbox", "discover"):
            html = (ROOT / f"{page}.html").read_text(encoding="utf8")
            for asset in ("js/frame.js", "css/frame.css"):
                with self.subTest(page=page, asset=asset):
                    self.assertTrue((ROOT / asset).is_file())
                    self.assertEqual(html.count("/web/" + asset), 1)

    def test_purchase_controls(self):
        html = (ROOT / "discover.html").read_text(encoding="utf8")
        for field in ("when", "price", "item", "saveIdea", "reserve"):
            self.assertEqual(html.count(f'id="{field}"'), 1)
