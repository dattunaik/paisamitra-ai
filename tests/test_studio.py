import tempfile,unittest,os
from unittest.mock import patch
from pathlib import Path
from fastapi.testclient import TestClient
from backend.main import app
from backend.database import journal as j

class Studio(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        db=patch.object(j,'DB',Path(d.name)/'journal.db')
        db.start()
        self.addCleanup(db.stop)
        self.c=self.client()
        self.c.post('/journal/sample')
        self.s=self.c.get('/api/v1/forecast').json()
        self.deal=dict(name='Trip',amount=300000,date=self.s['today'])
    def client(self,name=None):
        c=TestClient(app,headers={'X-Paisa':'1'})
        if name:
            self.assertEqual(c.post('/journal/access',json=dict(name=name,password='demo-password-123',mode='register')).status_code,200)
        return c
    def act(self,op,data=None,key='',status=200):
        r=self.c.post('/api/v1/actions',json=dict(version=self.s['version'],op=op,data=data or {},key=key))
        self.assertEqual(r.status_code,status,r.text[:150])
        return r.json()
    def test_bill(self):
        self.assertEqual(self.s['projection']['cap'],300000)
        self.s=self.act('event',dict(self.deal,kind='bill',amount=60000))
        self.assertEqual(self.s['projection']['cap'],240000)
        k=self.s['plan']['events'][-1]['id']
        paid=self.act('paid',key=k)
        self.assertEqual(paid['projection']['cap'],240000)
        self.assertEqual(len(paid['items']),len(self.s['items'])+1)
        self.act('paid',key=k,status=409)
    def test_approval(self):
        k=self.act('preview',self.deal)['key']
        self.act('approve',dict(self.deal,amount=1),k,409)
        self.act('approve',self.deal,k)
        self.assertEqual(len(self.act('approve',self.deal,k)['plan']['actions']),1)
    def test_expiry(self):
        k=self.act('preview',self.deal)['key']
        import time
        with patch('backend.services.studio.time.time',return_value=time.time()+601):
            self.act('approve',self.deal,k,409)
    def test_stale(self):
        k=self.act('preview',self.deal)['key']
        self.act('event',dict(self.deal,kind='goal'))
        self.act('approve',self.deal,k,409)
    def test_import(self):
        row=self.s['today']+',Unique Cafe,45.50,Other\n'
        n=len(self.s['items'])
        self.s=self.act('import',{'text':'date,label,amount,category\n'+row*2})
        self.assertEqual(len(self.s['items']),n+1)
        self.assertEqual(len(self.act('undo')['items']),n)
    def test_family(self):
        path='/api/v1/circle'
        a,b,c=[self.client(name) for name in ['alice123','bravo123','carol123']]
        a.post(path,json=dict(op='create'))
        key=a.post(path,json=dict(op='invite')).json()['code']
        self.assertEqual(b.post(path,json=dict(op='join',key=key)).json()['role'],'viewer')
        self.assertEqual(c.post(path,json=dict(op='join',key=key)).status_code,404)
        self.assertEqual(b.post(path,json=dict(op='post',amount=100)).status_code,403)
        self.assertEqual(a.get('/api/v1/forecast').json()['items'],[])
    def test_disable(self):
        with patch.dict(os.environ,PM_DISABLE_LIVE='1'):
            self.assertEqual(self.c.post('/transcribe').status_code,503)
            self.assertEqual(self.c.get('/api/v1/forecast').status_code,200)
