import unittest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


class PurchasePreview(unittest.TestCase):
    def preview(self, price, reserve=50):
        return client.post("/scenario", json=dict(limit=1000, price=price, reserve=reserve,
            entries=[dict(label="Today", rupees=700, day="today"),
                     dict(label="Yesterday", rupees=500, day="yesterday")]))

    def test_over(self):
        self.assertEqual(self.preview(350).json(), dict(available="300.00", after="-50.00",
                                                       cap="250.00", shortfall="100.00"))

    def test_exact(self):
        self.assertEqual(self.preview(300, 0).json()["after"], "0.00")

    def test_paise(self):
        self.assertEqual(self.preview("249.99").json()["after"], "50.01")

    def test_large_reserve(self):
        self.assertEqual(self.preview(10, 500).json()["cap"], "0.00")

    def test_invalid(self):
        for args in [(0,), (-1,), ("1.234",), (1,-2)]:
            self.assertEqual(self.preview(*args).status_code, 422)
