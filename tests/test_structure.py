import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from backend.database import journal
from backend.main import app
from main import app as original


class Structure(unittest.TestCase):
    def test_entry(self):
        self.assertIs(original, app)

    def test_storage(self):
        self.assertEqual(journal.DB, Path(__file__).resolve().parents[1]/"private_data"/"journal.sqlite3")

    def test_assets(self):
        client = TestClient(app)
        html = client.get("/app").text
        for path in ["/web/js/layout.js", "/web/css/night.css", "/web/js/coach.js"]:
            self.assertIn(path, html)
            self.assertEqual(client.get(path).status_code, 200)
