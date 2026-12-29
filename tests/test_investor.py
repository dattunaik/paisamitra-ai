import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.main import app
from backend.database import journal


class Investor(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        db=patch.object(journal,'DB',Path(folder.name)/'test.db')
        db.start()
        self.addCleanup(db.stop)
        self.c=TestClient(app,headers={'X-Paisa':'1'})
        self.c.post('/journal/sample?profile=1').raise_for_status()
        self.url='/api/v4/records'

    def test_profile(self):
        rows=self.c.get(self.url).json()
        self.assertEqual(len([x for x in rows if x['kind']=='Account']),4)
        self.assertEqual(sum(x['amount'] for x in rows if x['kind']=='Monthly income'),6500000)
        self.assertEqual(self.c.get('/api/v1/forecast').json()['projection']['cap'],750000)

    def test_private(self):
        other=TestClient(app,headers={'X-Paisa':'1'})
        self.assertEqual(other.get(self.url).status_code,401)
        other.post('/journal/sample').raise_for_status()
        key=self.c.get(self.url).json()[0]['id']
        self.assertEqual(other.post('/api/v4/remove/'+str(key)).status_code,404)

    def test_update(self):
        for v in (10,15):
            self.c.post(self.url,json=dict(name='Trip',kind='Goal',amount=100,progress=v)).raise_for_status()
        rows=[x for x in self.c.get(self.url).json() if x['name']=='Trip']
        self.assertEqual([r['progress'] for r in rows],[15])
        self.assertEqual(self.c.get("/api/v1/forecast").json()["projection"]["cap"],750000)
        self.c.post('/api/v4/remove/'+str(rows[0]['id'])).raise_for_status()
        self.assertFalse(any(x['name']=='Trip' for x in self.c.get(self.url).json()))

    def test_bad_values(self):
        for kind,v,n in [('Account',-1,0),('Goal',10,20),('Monthly limit',10,0),('Debt',1.2,0)]:
            self.assertEqual(self.c.post(self.url,json=dict(name='X',kind=kind,amount=v,progress=n)).status_code,422)
