from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ModuleBoundaries(unittest.TestCase):
    def test_browser_order(self):
        html = (ROOT / "frontend/discover.html").read_text(encoding="utf8")
        order = []
        for name in ("investor", "onboarding", "expense-draft", "decision", "mitra"):
            asset = f"js/{name}.js"
            self.assertTrue((ROOT / "frontend" / asset).is_file())
            self.assertEqual(html.count("/web/" + asset), 1)
            order.append(html.index("/web/" + asset))
        self.assertEqual(order, sorted(order))

    def test_fixture_boundary(self):
        from demo.portfolio import demo
        from backend.services import portfolio
        self.assertTrue(callable(demo))
        self.assertFalse(hasattr(portfolio, "demo"))
