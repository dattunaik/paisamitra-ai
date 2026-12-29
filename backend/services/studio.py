"""Versioned personal plans with explicit proposals and private household boards."""
import csv
import io
import json
import secrets
import time
from datetime import date, datetime, timedelta
from contextlib import closing
from decimal import Decimal, InvalidOperation
from typing import Literal, Annotated
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field, ConfigDict, ValidationError
from backend.database import journal as j
from .cashflow import forecast, compare, insights

router=APIRouter(prefix='/api/v1')
Money=Annotated[int,Field(strict=True,ge=0,le=9999999999)]
Name=Annotated[str,Field(min_length=1,max_length=60,pattern=r'\S')]
def require(ok,message='Invalid request',code=422):
    if not ok:raise HTTPException(code,message)

class Payload(BaseModel):
    model_config=ConfigDict(extra='forbid',str_strip_whitespace=True)
class Base(Payload):
    opening:Money
    buffer:Money
    daily:Money
    payday:date
class Event(Payload):
    name:Name
    kind:Literal['income','refund','pending','goal','bill']
    amount:Money
    date:date
    repeat:Literal['once','weekly','monthly']='once'
class Deal(Payload):
    name:Name
    amount:Money
    date:date
    remind:bool=True
class Command(Payload):
    version:str
    op:Literal['base','reserve','settle','release','match','paid','event','remove','pause','preview','approve','reject','cancel','snooze','import','undo','rule','revoke','reset','clear']
    data:dict=Field(default_factory=dict)
    key:str=Field(default='',max_length=80)
class Sheet(Payload):
    text:str=Field(max_length=120000)
class Rule(Payload):
    name:Name
    category:Name

def validate(cls,data):
    try:return cls.model_validate(data)
    except ValidationError:raise HTTPException(422,'Check the dates, names and amounts.') from None

def token():return secrets.token_hex(12)
def seed(sample):
    d=j.today()
    plan=dict(opening=None,events=[],actions=[],log=[],rules={},baseline=0)
    if sample:
        plan.update(start=str(d),payday=str(d+timedelta(days=10)),opening=1800000,daily=40000,buffer=200000)
        plan['events']=[dict(name='Rent',kind='bill',amount=900000,date=str(d+timedelta(days=3)),repeat='monthly',id=token()),
                        dict(name='Reimbursement',kind='pending',amount=100000,date=str(d+timedelta(days=2)),repeat='once',id=token())]
    return plan

def user(db,req):
    u=j.account(db,req)
    require(u,'Please sign in again.',401)
    return u

def get_plan(db,u):
    row=db.execute('SELECT data FROM studio WHERE owner=?',(u['id'],)).fetchone()
    if row:return json.loads(row[0])
    plan=seed(u['name'].startswith('sample-'))
    plan['baseline']=total(db,u)
    persist(db,u,plan)
    return plan

def total(db,u):
    return db.execute('SELECT coalesce(sum(amount),0) FROM expenses WHERE owner=?',(u['id'],)).fetchone()[0]

def persist(db,u,p):
    db.execute('INSERT OR REPLACE INTO studio VALUES(?,?)',(u['id'],json.dumps(p,ensure_ascii=False)))

def view(db,u,p):
    data=j.state(db,u)
    result=forecast(p,j.today(),total(db,u)-p['baseline'])
    return dict(version=data['version'],today=data['date'],name=data['name'],plan=p,projection=result,
                insights=insights(data['items'],j.today()),sessions=db.execute('SELECT count(*) FROM sessions WHERE owner=? AND expires>?',(u['id'],time.time())).fetchone()[0],
                items=data['items'],categories=list(j.RULES))

@router.get('/forecast')
def read(request:Request):
    with closing(j.connect()) as db,db:
        db.execute('BEGIN IMMEDIATE')
        u=user(db,request)
        return view(db,u,get_plan(db,u))

def parse_csv(data,book,rules):
    reader=csv.DictReader(io.StringIO(data.lstrip('\ufeff')))
    require(reader.fieldnames in (['date','label','amount','category'],['Date (IST)','Expense','Category','Amount (INR)']),
            'Use date,label,amount,category or a PaisaMitra CSV.')
    known={(r['day'],r['label'].casefold(),r['amount']) for r in book['items']}
    rows=[]
    for i,r in enumerate(reader,2):
        require(i<=201,'Import up to 200 rows at a time.')
        try:
            fields=[x.strip() for x in r.values()]
            if reader.fieldnames[0]=='date':day,name,value,category=fields
            else:day,name,category,value=fields
            price=Decimal(value)
            if not (price.is_finite() and 0<price<100000000 and price.as_tuple().exponent>=-2 and len(name) in range(1,81) and date.fromisoformat(day)<=j.today()):raise ValueError()
            day=str(date.fromisoformat(day))
        except (ValueError,InvalidOperation,AttributeError,TypeError,OverflowError):
            raise HTTPException(422,f'Check CSV row {i}.') from None
        cat=category or rules.get(name.casefold()) or j.classify(name)
        require(cat in j.RULES,f'Unknown category at row {i}.')
        key=day,name.casefold(),format(price,'.2f')
        rows.append(dict(day=day,label=name,amount=int(price*100),category=cat,skip=key in known))
        known.add(key)
    require(rows,'No rows found.')
    return rows

@router.post('/preview-import')
def preview_import(body:Sheet,request:Request):
    j.require_action(request)
    with closing(j.connect()) as db,db:
        db.execute('BEGIN IMMEDIATE')
        u=user(db,request)
        return parse_csv(body.text,j.state(db,u),get_plan(db,u)['rules'])

def project(db,u,p):
    projection=forecast(p,j.today(),total(db,u)-p['baseline'])
    require(projection,'Confirm an opening balance and a future payday first.')
    return projection

def check_date(d):
    require(j.today()<d<=j.today()+timedelta(days=90),'Choose a payday within the next 90 days.')

@router.post('/actions')
def act(body:Command,request:Request):
    j.require_action(request)
    with closing(j.connect()) as db,db:
        db.execute('BEGIN IMMEDIATE')
        u=user(db,request)
        p=get_plan(db,u)
        op,key=body.op,body.key
        today=j.today()
        version=u['revision']+str(today)
        action=next((x for x in p['actions'] if x['id']==key),None)
        if action and (op,action['status']) in [('approve','approved'),('reserve','reserved'),('settle','spent'),('release','released')]:
            return view(db,u,p)
        require(body.version==version,'Journal changed. Reload and review again.',409)
        label=op
        if op=='reset':
            require(u['name'].startswith('sample-'),'Sample accounts only.',403)
            require(not any(a['status']=='reserved' for a in p['actions']),'Release active holds before reset.')
            p=seed(True)
            p['baseline']=total(db,u)
        elif op=='base':
            a=validate(Base,body.data)
            check_date(a.payday)
            p.update(a.model_dump(mode='json'),start=str(today),baseline=total(db,u))
            label='Confirmed opening funds'
        elif op=='event':
            e=validate(Event,body.data)
            require(len(p['events'])<150 and e.amount>0 and today<=e.date<=today+timedelta(days=730),'Check the amount and future date or remove old entries.')
            require(e.kind!='goal' or e.repeat=='once','Goals are one-time reserves.')
            p['events'].append(dict(id=token(),**e.model_dump(mode='json')))
            label='Added '+e.kind+' · '+e.name
        elif op in ('remove','pause'):
            e=next((x for x in p['events'] if x['id']==key),None)
            require(e,'Entry unavailable.',404)
            if op=='remove':p['events'].remove(e)
            else:e['paused']=not e.get('paused')
            label=('Removed' if op=='remove' else 'Paused' if e['paused'] else 'Resumed')+' · '+e['name']
        elif op in ('settle','release'):
            require(action and action['status']=='reserved','Hold unavailable.',409)
            if op=='settle':
                db.execute('INSERT INTO expenses(owner,day,label,amount,category) VALUES(?,?,?,?,?)',
                           (u['id'],str(today),action['name'],action['amount'],j.classify(action['name'])))
            action.update(status='spent' if op=='settle' else 'released',reminder=None)
            label=action['status'].title()+' · '+action['name']
        elif op=='match':
            e=next((x for x in p['events'] if x['id']==key),None)
            require(e and e['kind']=='bill' and e['repeat']=='once' and not e.get('paused'),'Choose an active one-time bill.')
            row=db.execute('SELECT * FROM expenses WHERE owner=? AND id=?',(u['id'],int(body.data.get('id',0)) if type(body.data.get('id'))==int and 0<body.data['id']<2**63 else 0)).fetchone()
            require(row and row['amount']==e['amount'] and row['day']==e['date'] and row['label'].casefold()==e['name'].casefold() and row['id'] not in p.get('matched',[]),'Exact unused match required.',409)
            p.setdefault('matched',[]).append(row['id'])
            p['events'].remove(e)
            label='Matched · '+e['name']
        elif op=='paid':
            e=next((x for x in p['events'] if x['id']==key),None)
            require(e and e['kind']=='bill' and e['repeat']=='once' and e['date']>=str(today) and not e.get('paused'),'Select an active upcoming one-time bill.')
            db.execute('INSERT INTO expenses(owner,day,label,amount,category) VALUES(?,?,?,?,?)',
                       (u['id'],str(today),e['name'],e['amount'],j.classify(e['name'])))
            p['events'].remove(e)
            label='Recorded payment · '+e['name']
        elif op=='preview':
            deal=validate(Deal,body.data)
            proj=project(db,u,p)
            require(str(today)<=str(deal.date)<p['payday'] and deal.amount>0,'Select a positive amount and a day before payday.')
            check=compare(proj,deal.amount,str(deal.date))
            key=secrets.token_hex(16)
            p['proposal']=dict(key=key,data=deal.model_dump(mode='json'),expires=int(time.time())+600,version=version)
            persist(db,u,p)
            return dict(**check,version=version,key=key)
        elif op in ('approve','reserve'):
            deal=validate(Deal,body.data)
            proposal=p.get('proposal',{})
            require(proposal.get('key')==key and proposal.get('version')==version and proposal.get('data')==deal.model_dump(mode='json') and proposal.get('expires',0)>time.time() and not action,'Refresh the proposal.',409)
            proj=project(db,u,p)
            require(str(today)<=str(deal.date)<p['payday'] and deal.amount>0,'Check purchase date or price.')
            check=compare(proj,deal.amount,str(deal.date))
            require(check['difference']>=0 and not check['prior'],'Choose a smaller amount or review your plan.',409)
            if op=='reserve':
                require(deal.amount<=proj['cap'],'A hold protects funds immediately. Lower the amount.',409)
            require(len(p['actions'])<100,'Clear inactive plans first.')
            p['actions'].insert(0,dict(id=key,**deal.model_dump(mode='json'),status='reserved' if op=='reserve' else 'approved',reminder=str(deal.date) if deal.remind else None))
            label=('Reserved · ' if op=='reserve' else 'Approved comparison · ')+deal.name
        elif op in ('cancel','snooze'):
            require(action and action['status']=='approved','Plan unavailable.',404)
            if op=='cancel':action.update(status='cancelled',reminder=None)
            else:action['reminder']=str(today+timedelta(days=1))
            label=op.title()+' · '+action['name']
        elif op=='clear':
            p['actions']=[a for a in p['actions'] if a['status']=='reserved' or (a['status']=='approved' and a['date']>=str(today))]
        elif op=='rule':
            r=validate(Rule,body.data)
            require(r.category in j.RULES and len(p['rules'])<100)
            p['rules'][r.name.casefold()]=r.category
            label='Import rule · '+r.name
        elif op=='import':
            rows=parse_csv(validate(Sheet,body.data).text,j.state(db,u),p['rules'])
            ids=[]
            for row in rows:
                if not row['skip']:
                    ids.append(db.execute('INSERT INTO expenses(owner,day,label,amount,category) VALUES(?,?,?,?,?)',
                                          (u['id'],row['day'],row['label'],row['amount'],row['category'])).lastrowid)
            require(ids,'No new entries to import.')
            p['batch']=ids
            label=f'Imported {len(ids)} expenses'
        elif op=='undo':
            require(p.get('batch') and p.get('batchVersion')==version,'Undo is available only immediately after import.',409)
            db.executemany('DELETE FROM expenses WHERE id=? AND owner=?',[(i,u['id']) for i in p.pop('batch')])
            label='Undid import'
        elif op=='revoke':
            db.execute('DELETE FROM sessions WHERE owner=? AND token<>?',(u['id'],j.fingerprint(request.cookies[j.COOKIE])))
            label='Signed out other devices'
        elif op=='reject':
            label='Discarded purchase proposal'
        p.pop('proposal',None)
        revision=token()
        if op=='import':p['batchVersion']=revision+str(today)
        db.execute('UPDATE users SET revision=? WHERE id=?',(revision,u['id']))
        p['log']=[dict(label=label,at=datetime.now(j.IST).strftime('%d %b %Y · %H:%M IST'))]+p['log'][:99]
        persist(db,u,p)
        return view(db,user(db,request),p)


class Circle(Payload):
    op:Literal['read','create','invite','join','leave','kick','post','remove']
    label:Name='Family'
    key:str=Field(default='',max_length=80)
    role:Literal['viewer','editor']='viewer'
    amount:Money=0
    kind:Literal['expense','contribution','target']='expense'
    number:int=0


@router.post('/circle')
def circle(body:Circle,request:Request):
    j.require_action(request)
    with closing(j.connect()) as db,db:
        db.execute('BEGIN IMMEDIATE')
        u=user(db,request)
        uid=u['id']
        require(not u['name'].startswith('sample-') or body.op=='read','Use a personal account for shared spaces.',403)
        m=db.execute('SELECT * FROM members WHERE member=?',(uid,)).fetchone()
        code=''
        if body.op in ('create','join'):
            require(not m,'Leave your existing space first.',409)
            if body.op=='create':
                db.execute('INSERT INTO circles(owner,title) VALUES(?,?)',(uid,body.label))
                db.execute("INSERT INTO members VALUES(?,?,'owner')",(uid,uid))
            else:
                c=db.execute('SELECT * FROM circles WHERE invite=? AND expires>?',(j.fingerprint(body.key),time.time())).fetchone()
                require(c,'Invalid or expired invite.',404)
                db.execute('INSERT INTO members VALUES(?,?,?)',(c['owner'],uid,c['role']))
                db.execute('UPDATE circles SET invite=NULL WHERE owner=?',(c['owner'],))
        elif body.op!='read':
            require(m,'Space unavailable.',403)
            owner=m['owner']
            if body.op in ('invite','kick'):
                require(owner==uid,'Owner access required.',403)
                if body.op=='invite':
                    code=secrets.token_urlsafe(20)
                    db.execute('UPDATE circles SET invite=?,expires=?,role=? WHERE owner=?',(j.fingerprint(code),int(time.time())+3600,body.role,uid))
                else:
                    require(body.number!=uid)
                    db.execute('DELETE FROM members WHERE owner=? AND member=?',(uid,body.number))
            elif body.op=='leave':
                if owner==uid:
                    for table in ('members','shared','circles'):
                        db.execute(f'DELETE FROM {table} WHERE owner=?',(uid,))
                else:db.execute('DELETE FROM members WHERE member=?',(uid,))
            else:
                require(m['role']!='viewer','Read-only membership.',403)
                if body.op=='post':
                    require(body.amount>0)
                    post=db.execute('INSERT INTO shared(owner,author,label,amount,kind,day) VALUES(?,?,?,?,?,?)',
                               (owner,uid,body.label,body.amount,body.kind,str(j.today())))
                    db.execute('UPDATE shared SET headcount=(SELECT count(*) FROM members WHERE owner=?) WHERE id=?',(owner,post.lastrowid))
                else:
                    db.execute('DELETE FROM shared WHERE owner=? AND id=? AND (author=? OR owner=?)',(owner,body.number,uid,uid))
        m=db.execute('SELECT * FROM members WHERE member=?',(uid,)).fetchone()
        if not m:return {}
        owner=m['owner']
        return dict(title=db.execute('SELECT title FROM circles WHERE owner=?',(owner,)).fetchone()[0],role=m['role'],me=uid,code=code,
                    members=[dict(r) for r in db.execute('SELECT member,name,role FROM members JOIN users ON users.id=member WHERE owner=?',(owner,))],
                    entries=[dict(r) for r in db.execute('SELECT * FROM shared WHERE owner=? ORDER BY id DESC',(owner,))])
