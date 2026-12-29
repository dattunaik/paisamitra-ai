import os, tempfile, unittest
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.main import app
from backend.database import journal as j


class Product(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        db=patch.object(j,'DB',Path(folder.name)/'book.db')
        db.start()
        self.addCleanup(db.stop)
        self.client=TestClient(app,headers={'X-Paisa':'1'})
        self.goal=dict(title='Trip',target=3000,saved=500,due=str(j.today()+timedelta(days=9)))

    def sample(self):
        self.assertEqual(self.client.post('/journal/sample').status_code,200)
        self.version=self.read()['version']

    def read(self):
        return self.client.get('/journal').json()

    def plan(self,goal=None,save=False):
        return self.client.post('/journal/planner',json=dict(version=self.version,goal=goal,approve=save))

    def test_anonymous(self):
        self.version='none'
        self.assertEqual(self.plan().status_code,401)
        self.assertEqual(self.client.get('/journal/export').status_code,401)

    def test_cross_site(self):
        self.assertEqual(self.client.post('/journal/sample',headers={'Sec-Fetch-Site':'cross-site'}).status_code,403)

    def test_sample(self):
        self.sample()
        self.assertEqual(len(self.read()['items']),426)
        self.assertEqual(self.client.post('/journal/sample').status_code,409)
        self.assertEqual(self.plan().json()['week'],726800)

    def test_no_write(self):
        self.sample()
        result=self.plan(self.goal).json()
        self.assertEqual((result['reserve'],result['spend']),(25000,96000))
        self.assertIsNone(self.plan().json()['goal'])

    def test_round_up(self):
        self.sample()
        self.assertEqual(self.plan(dict(self.goal,target='3000.01')).json()['reserve'],25001)

    def test_short(self):
        self.sample()
        self.assertEqual(self.plan(dict(self.goal,due=str(j.today()))).json()['short'],129000)

    def test_saved(self):
        self.sample()
        self.plan(self.goal,True).raise_for_status()
        self.assertEqual(self.plan(self.goal,True).status_code,409)
        self.version=self.read()['version']
        self.assertEqual(self.plan().json()['goal']['title'],'Trip')
        self.assertIsNone(self.plan(None,True).json()['goal'])

    def test_owner(self):
        self.sample()
        self.plan(self.goal,True).raise_for_status()
        self.client.post('/journal/logout')
        self.sample()
        self.assertIsNone(self.plan().json()['goal'])

    def test_invalid(self):
        self.sample()
        for update in [dict(saved=4000),dict(due=str(j.today()-timedelta(days=1))),dict(target='2.005')]:
            self.assertEqual(self.plan(dict(self.goal,**update)).status_code,422)

    def test_csv(self):
        self.sample()
        self.client.post('/journal/confirm',json=dict(version=self.version,limit=2000,entries=[dict(label='=1+2',rupees=10,day='today')])).raise_for_status()
        data=self.client.get('/journal/export')
        self.assertIn("'=1+2",data.text)
        self.assertEqual(data.headers['cache-control'],'no-store')

    def test_delete(self):
        password='a-unique-test-password'
        self.client.post('/journal/access',json=dict(mode='register',name='unit_test',password=password)).raise_for_status()
        data=dict(version=self.read()['version'],password='wrong-password')
        self.assertEqual(self.client.post('/journal/close',json=data).status_code,403)
        self.client.post('/journal/close',json=dict(data,password=password)).raise_for_status()
        self.assertEqual(self.read(),{})

    def test_pilot(self):
        with patch.dict(os.environ,{'PM_PILOT':'1'}):
            self.assertEqual(self.client.post('/journal/sample').status_code,403)
            self.client=TestClient(app,base_url='https://localhost',headers={'X-Paisa':'1'})
            self.sample()
            self.assertEqual(self.client.post('/extract',json={'text':'test'}).status_code,403)
            self.client.post('/journal/coach',json=dict(version=self.version,language='en-IN',topic='week')).raise_for_status()

    def test_headers(self):
        response=self.client.get('/')
        self.assertIn('Talk money',response.text)
        self.assertIn("frame-ancestors 'none'",response.headers['content-security-policy'])
        self.assertIn('Savings assistant',self.client.get('/app').text)
