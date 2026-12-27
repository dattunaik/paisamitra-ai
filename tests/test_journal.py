import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.main import app
from backend.database import journal

HEAD = {"X-Paisa":"1"}
CREDS = dict(name="demo1", password="demo-password-123", mode="register")


class Journal(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        mock = patch.object(journal,"DB",Path(folder.name)/"ledger.db")
        mock.start()
        self.addCleanup(mock.stop)
        self.c = TestClient(app, headers=HEAD)
        self.assertEqual(self.c.post("/journal/access",json=CREDS).status_code,200)
        self.payload = dict(version=self.read()["version"],limit=1000,entries=[
            dict(label="Tea",rupees="45.15",day="today"),
            dict(label="Bus",rupees=100,day="yesterday")])

    def read(self):
        return self.c.get("/journal").json()

    def save(self):
        return self.c.post("/journal/confirm",json=self.payload).status_code

    def test_replay(self):
        self.assertEqual(self.save(),200)
        self.assertEqual(self.save(),409)
        self.assertEqual(self.read()["left"],"954.85")

    def test_login(self):
        self.save()
        self.c.post("/journal/logout")
        self.assertEqual(self.read(),{})
        self.assertEqual(self.save(),401)
        self.c.post("/journal/access",json={**CREDS,"mode":"login"})
        self.assertEqual(len(self.read()["items"]),2)

    def test_other_owner(self):
        self.save()
        key=self.read()["items"][0]["id"]
        self.c.post("/journal/access",json={**CREDS,"name":"second"})
        self.assertEqual(self.read()["items"],[])
        self.payload.update(entries=[],remove=key,version=self.read()["version"])
        self.assertEqual(self.save(),404)

    def test_delete(self):
        self.save()
        self.payload.update(entries=[],remove=self.read()["items"][0]["id"],version=self.read()["version"])
        self.assertEqual(self.save(),200)
        self.assertEqual(self.read()["spent"],"0.00")

    def test_invalid_batch(self):
        self.payload["entries"][1]["day"]="earlier"
        self.assertEqual(self.save(),422)
        self.assertFalse(self.read()["items"])

    def test_preview(self):
        r=self.c.post("/scenario",json=dict(limit=1000,saved=700,entries=[],price=350,reserve=50))
        self.assertEqual(r.json()["cap"],"250.00")
        self.assertFalse(self.read()["items"])

    def test_access(self):
        self.assertEqual(TestClient(app).post("/journal/access",json=CREDS).status_code,403)
        bad={**CREDS,"mode":"login","password":"invalid-test-123"}
        self.assertEqual(self.c.post("/journal/access",json=bad).status_code,401)
