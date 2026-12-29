import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.main import app
from backend.services import coach
from backend.database import journal


class MitraSummary(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        db=patch.object(journal,'DB',Path(folder.name)/'test.db')
        db.start()
        self.addCleanup(db.stop)
        self.c=TestClient(app,headers={'X-Paisa':'1'})
        self.c.post('/journal/sample?profile=1').raise_for_status()
    def test_kabir(self):
        before=self.c.get('/journal').json()
        for topic,lang in [('month','te-IN'),('month','hi-IN'),('today','en-IN')]:
            r=self.c.get('/journal/summary',params={'topic':topic,'language':lang})
            self.assertEqual(r.status_code,200)
            self.assertEqual(r.json()['text'],coach.answer(before,topic,lang))
            self.assertEqual(r.headers['cache-control'],'no-store')
        self.assertEqual(self.c.get('/journal').json(),before)
    def test_limits(self):
        self.assertEqual(self.c.get('/journal/summary?topic=ask&language=en-IN').status_code,422)
        self.c.cookies.clear()
        self.assertEqual(self.c.get('/journal/summary?topic=today&language=en-IN').status_code,401)
