import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.main import app
from backend.database import journal


class Dashboard(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        db=Path(folder.name)/"demo.db"
        mock=patch.object(journal,"DB",db)
        mock.start()
        self.addCleanup(mock.stop)
        with sqlite3.connect(db) as old:
            old.execute("CREATE TABLE expenses(id INTEGER PRIMARY KEY,owner INTEGER,label TEXT,amount INTEGER,day TEXT)")
            old.execute("INSERT INTO expenses VALUES(1,1,'Petrol',50000,?)",(journal.today().isoformat(),))
        old.close()
        self.c=TestClient(app,headers={"X-Paisa":"1"})
        self.register("one")

    def register(self,name):
        self.c.post("/journal/access",json=dict(name=name,password="fake-password-12",mode="register"))

    def read(self):
        return self.c.get("/journal").json()

    def edit(self,version,category="Food"):
        return self.c.post("/journal/confirm",json=dict(version=version,limit=1000,
            edit=dict(id=1,label="Breakfast",amount="80.25",category=category))).status_code

    def test_upgrade(self):
        self.assertEqual(self.read()["items"][0]["category"],"Transport")
        self.assertEqual(self.read()["spent"],"500.00")

    def test_correction(self):
        v=self.read()["version"]
        self.assertEqual(self.edit(v),200)
        self.assertEqual(self.read()["left"],"919.75")
        self.assertEqual(self.read()["items"][0]["category"],"Food")
        self.assertEqual(self.edit(v),409)

    def test_scope(self):
        self.register("two")
        self.assertEqual(self.edit(self.read()["version"]),404)

    def test_invalid_category(self):
        self.assertEqual(self.edit(self.read()["version"],"invalid"),422)
        self.assertEqual(journal.classify("unknown"),"Other")
