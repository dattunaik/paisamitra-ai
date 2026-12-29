import hmac,os,tempfile,unittest
from unittest.mock import patch
from pathlib import Path
from fastapi.testclient import TestClient
from backend.main import app
from backend.database import journal as j

class Decisions(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        db=patch.object(j,'DB',Path(d.name)/'demo.db')
        db.start()
        self.addCleanup(db.stop)
        self.c=self.client()
        self.c.post('/journal/sample').raise_for_status()
        self.s=self.c.get('/api/v1/forecast').json()
        self.data=dict(name='Tickets',amount=200000,date=self.s['today'],remind=False)

    def client(self,name=None):
        c=TestClient(app,headers={'X-Paisa':'1'})
        if name:
            c.post('/journal/access',json=dict(name=name,password='test-local-demo-42',mode='register')).raise_for_status()
        return c

    def act(self,op,key='',data=None,status=200):
        r=self.c.post('/api/v1/actions',json=dict(op=op,key=key,version=self.s['version'],data=data or {}))
        self.assertEqual(r.status_code,status,r.text[:150])
        if 'projection' in r.json():self.s=r.json()
        return r.json()

    def hold(self):
        k=self.act('preview',data=self.data)['key']
        self.act('reserve',k,self.data)
        return k

    def test_combined(self):
        self.hold()
        self.assertEqual(self.s['projection']['cap'],100000)
        k=self.act('preview',data=self.data)['key']
        self.act('reserve',k,self.data,409)

    def test_release(self):
        k=self.hold()
        self.act('clear')
        self.assertEqual(self.s['projection']['held'],200000)
        self.act('release',k)
        self.assertEqual(self.s['projection']['cap'],300000)

    def test_settlement(self):
        k=self.hold()
        self.act('settle',k)
        self.act('settle',k)
        self.assertEqual(len(self.s['items']),427)
        self.assertEqual(self.s['projection']['cap'],100000)

    def test_match(self):
        self.act('settle',self.hold())
        self.act('event',data=dict(name='Tickets',amount=200000,date=self.s['today'],kind='bill'))
        k=self.s['plan']['events'][-1]['id']
        self.act('match',k,{'id':-1},409)
        self.act('match',k,{'id':self.s['items'][0]['id']})
        self.assertEqual(len(self.s['items']),427)
        self.assertEqual(self.s['projection']['cap'],100000)

    def test_samples(self):
        profiles=self.c.get('/api/v3/profiles').json()
        self.assertEqual(len(profiles),6)
        for i,f in enumerate(profiles):
            self.assertIsInstance(f['idea'],str)
            self.assertGreater(f['price'],0)
            c=self.client()
            c.post('/journal/sample?profile='+str(i)).raise_for_status()
            state=c.get('/api/v1/forecast').json()
            self.assertEqual(len(state['items']),426)
            self.assertEqual(state['plan']['profile'],i)
            self.assertGreater(state['projection']['cap'],0)
        self.assertEqual(self.client().post('/journal/sample?profile=6').status_code,422)

    def test_delay(self):
        self.assertEqual(self.c.get('/api/v3/delay?days=10').json()['gap'],100000)
        self.assertEqual(self.c.get('/api/v1/forecast').json()['projection']['cap'],300000)

    def test_historical(self):
        a,b=self.client('member1'),self.client('member2')
        path='/api/v1/circle'
        a.post(path,json=dict(op='create')).raise_for_status()
        a.post(path,json=dict(op='post',amount=900)).raise_for_status()
        key=a.post(path,json=dict(op='invite')).json()['code']
        r=b.post(path,json=dict(op='join',key=key)).json()
        self.assertEqual(r['entries'][0]['headcount'],1)
        self.assertEqual(len(r['members']),2)

    def test_admin(self):
        token='local-only-test-token-12345678'
        self.c.post('/api/v3/rating',json={'stars':4,'reason':'Ease'}).raise_for_status()
        with patch.dict(os.environ,PM_ADMIN_TOKEN=token):
            self.assertEqual(self.c.post('/api/v3/metrics').status_code,403)
            self.assertEqual(self.c.post('/api/v3/metrics',headers={'X-Admin':token}).json()['average'],4)

    def test_sandbox_limits(self):
        with patch.dict(os.environ,RAZORPAY_KEY_ID='rzp_live_blocked',RAZORPAY_KEY_SECRET='fake'):
            self.assertEqual(self.c.post('/api/v3/orders',json={'plan':'Plus'}).status_code,403)
            self.assertEqual(self.client('personal').post('/api/v3/orders',json={'plan':'Plus'}).status_code,503)

    def test_checkout(self):
        c=self.client('paytest')
        order=dict(id='order_test',amount=9900,currency='INR')
        pay=dict(id='pay_test',order_id='order_test',amount=9900,status='captured',currency='INR')
        proof=dict(razorpay_order_id='order_test',razorpay_payment_id='pay_test',razorpay_signature='0'*64)
        with patch.dict(os.environ,RAZORPAY_KEY_ID='rzp_test_demo',RAZORPAY_KEY_SECRET='fake',PAYMENT_MODE='test'),patch('backend.services.local.gateway',side_effect=[order,pay,dict(order,status='paid',amount_paid=9900)]) as gateway:
            c.post('/api/v3/orders',json={'plan':'Plus'}).raise_for_status()
            self.assertEqual(c.post('/api/v3/verify',json=proof).status_code,403)
            proof['razorpay_signature']=hmac.new(b'fake',b'order_test|pay_test','sha256').hexdigest()
            self.assertEqual(self.c.post('/api/v3/verify',json=proof).status_code,404)
            for _ in range(2):c.post('/api/v3/verify',json=proof).raise_for_status()
            self.assertEqual(gateway.call_count,3)
