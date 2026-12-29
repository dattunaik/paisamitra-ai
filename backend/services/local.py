"""Local product tools. Razorpay orders are sandbox-only and never auto-renew."""
import os, time, secrets, hmac, hashlib, re
from contextlib import closing
from datetime import timedelta
import httpx
from fastapi import APIRouter,Request,HTTPException
from pydantic import BaseModel,Field
from typing import Literal
from .studio import user, get_plan, total, require
from .profiles import catalog
from .cashflow import forecast
from backend.database import journal as j

router=APIRouter(prefix='/api/v3')
prices={'Plus':9900,'Family':14900}

def connect():
    db=j.connect()
    db.executescript("""
    CREATE TABLE IF NOT EXISTS sandbox(id TEXT PRIMARY KEY,owner INTEGER,plan TEXT,amount INTEGER,created INTEGER,payment TEXT UNIQUE,paid INTEGER);
    CREATE TABLE IF NOT EXISTS ratings(owner INTEGER PRIMARY KEY,stars INTEGER,reason TEXT);
    CREATE TRIGGER IF NOT EXISTS remove_local AFTER DELETE ON users BEGIN
       DELETE FROM sandbox WHERE owner=OLD.id;
       DELETE FROM ratings WHERE owner=OLD.id;
    END;
    """)
    return db

@router.get('/profiles')
def profiles():return catalog()

@router.get('/delay')
def delay(request:Request,days:int=7):
    require(0<=days<=30,'Choose up to 30 extra days.')
    with closing(connect()) as db,db:
        db.execute('BEGIN IMMEDIATE')
        u=user(db,request)
        p=get_plan(db,u)
        require(p.get('payday','')>str(j.today()),'Refresh opening funds first.')
        from datetime import date
        p['payday']=str(date.fromisoformat(p['payday'])+timedelta(days=days))
        return forecast(p,j.today(),total(db,u)-p['baseline'])

class Rating(BaseModel):
    stars:int=Field(ge=1,le=5)
    reason:Literal['Ease','Clarity','Voice','Planning','Household']

@router.post('/rating')
def rating(body:Rating,request:Request):
    j.require_action(request)
    with closing(connect()) as db,db:
        db.execute('BEGIN IMMEDIATE')
        u=user(db,request)
        db.execute('INSERT OR REPLACE INTO ratings VALUES(?,?,?)',(u['id'],body.stars,body.reason))
        return {'ok':True}

@router.post('/metrics')
def metrics(request:Request):
    j.require_action(request)
    secret=os.getenv('PM_ADMIN_TOKEN','')
    require(os.getenv('PM_PILOT')!='1' and len(secret)>=24 and secrets.compare_digest(request.headers.get('X-Admin','').encode(),secret.encode()),'Local operator token required.',403)
    with closing(connect()) as db:
        return dict(accounts=db.execute("SELECT count(*) FROM users WHERE name NOT LIKE 'sample-%'").fetchone()[0],
            samples=db.execute("SELECT count(*) FROM users WHERE name LIKE 'sample-%'").fetchone()[0],
            households=db.execute('SELECT count(*) FROM circles').fetchone()[0],
            ratings=db.execute('SELECT count(*) FROM ratings').fetchone()[0],
            average=db.execute('SELECT round(avg(stars),1) FROM ratings').fetchone()[0],
            sandboxOrders=db.execute('SELECT count(*) FROM sandbox').fetchone()[0],
            verifiedOrders=db.execute('SELECT count(*) FROM sandbox WHERE paid IS NOT NULL').fetchone()[0])

def keys():
    k,s=os.getenv('RAZORPAY_KEY_ID',''),os.getenv('RAZORPAY_KEY_SECRET','')
    return (k,s) if k.startswith('rzp_test_') and s and os.getenv('PAYMENT_MODE','test')=='test' and os.getenv('PM_PILOT')!='1' else None

def gateway(method,path,payload=None):
    require(keys(),'Configure local test keys first.',503)
    try:
        r=httpx.request(method,'https://api.razorpay.com/v1/'+path,json=payload,auth=keys(),timeout=12)
        r.raise_for_status()
        result=r.json()
        if isinstance(result,dict):return result
    except (ValueError,httpx.HTTPError):pass
    raise HTTPException(502,'Test gateway unavailable. Check credentials or retry verification.')

@router.get('/orders')
def history(request:Request):
    with closing(connect()) as db:
        u=user(db,request)
        rows=db.execute('SELECT id,plan,amount,created,paid FROM sandbox WHERE owner=? ORDER BY created DESC LIMIT 30',(u['id'],))
        return dict(enabled=bool(keys()) and not u['name'].startswith('sample-'),orders=[dict(r) for r in rows])

class Order(BaseModel):
    plan:Literal['Plus','Family']

@router.post('/orders')
def create(body:Order,request:Request):
    j.require_action(request)
    with closing(connect()) as db:
        u=user(db,request)
        require(not u['name'].startswith('sample-'),'Use a personal test account.',403)
        require(keys(),'Only configured Razorpay test keys are allowed.',503)
        amount=prices[body.plan]
        receipt=secrets.token_hex(14)
        data=gateway('POST','orders',dict(amount=amount,currency='INR',receipt=receipt))
        require(re.fullmatch('order_[a-zA-Z0-9]+',str(data.get('id'))) and data.get('amount')==amount and data.get('currency')=='INR','Invalid order.',502)
        with db:
            db.execute('BEGIN IMMEDIATE')
            require(user(db,request)['id']==u['id'],'Sign in again.',401)
            db.execute('INSERT INTO sandbox VALUES(?,?,?,?,?,NULL,NULL)',(data['id'],u['id'],body.plan,amount,int(time.time())))
        return dict(key=keys()[0],order_id=data['id'],amount=amount,currency='INR')

class Proof(BaseModel):
    razorpay_payment_id:str=Field(pattern='^pay_[a-zA-Z0-9]+$',max_length=80)
    razorpay_order_id:str=Field(pattern='^order_[a-zA-Z0-9]+$',max_length=80)
    razorpay_signature:str=Field(pattern='^[a-f0-9]{64}$')

@router.post('/verify')
def verify(body:Proof,request:Request):
    j.require_action(request)
    require(keys(),'Test mode required.',503)
    with closing(connect()) as db,db:
        u=user(db,request)
        row=db.execute('SELECT * FROM sandbox WHERE id=? AND owner=?',(body.razorpay_order_id,u['id'])).fetchone()
        require(row,'Order unavailable.',404)
        oid,pid=row['id'],body.razorpay_payment_id
        expected=hmac.new(keys()[1].encode(),(oid+'|'+pid).encode(),hashlib.sha256).hexdigest()
        require(hmac.compare_digest(expected,body.razorpay_signature),'Invalid payment signature.',403)
        if row['paid'] and row['payment']==pid:return {'verified':True}
        p=gateway('GET','payments/'+pid)
        order=gateway('GET','orders/'+oid)
        require(p.get('id')==pid and p.get('order_id')==order.get('id')==oid and p.get('status')=='captured' and order.get('status')=='paid' and p.get('amount')==row['amount']==order.get('amount_paid') and p.get('currency')==order.get('currency')=='INR','Capture or amount not confirmed. Retry verification.',409)
        db.execute('BEGIN IMMEDIATE')
        require(db.execute('UPDATE sandbox SET payment=?,paid=? WHERE id=? AND owner=? AND paid IS NULL',(pid,int(time.time()),oid,u['id'])).rowcount,'Order already processed.',409)
        return {'verified':True}
