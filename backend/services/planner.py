"""Account-scoped, deterministic savings planner. All amounts use integer paise."""
from collections import Counter
from contextlib import closing
from datetime import date, timedelta
from decimal import Decimal
import csv
import io
import secrets
import time

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, Field
from backend.database import journal as j
from demo.sample import expenses

router = APIRouter(prefix='/journal')


def prepare(db):
    db.execute('CREATE TABLE IF NOT EXISTS goals(owner INTEGER PRIMARY KEY, title TEXT, target INTEGER, saved INTEGER, due TEXT)')
    db.execute('CREATE TABLE IF NOT EXISTS trials(owner INTEGER PRIMARY KEY, expires INTEGER)')


def member(db, request, version=None):
    user = j.account(db,request)
    if not user:
        raise HTTPException(401,'Sign in again.')
    if version is not None and version != user['revision']+j.today().isoformat():
        raise HTTPException(409,'Your journal changed. Reload before continuing.')
    return user


class Goal(BaseModel):
    title: str = Field(min_length=1,max_length=48,pattern=r'\S')
    target: Decimal = Field(gt=0,max_digits=10,decimal_places=2)
    saved: Decimal = Field(ge=0,max_digits=10,decimal_places=2)
    due: date


class Decision(BaseModel):
    version: str
    goal: Goal | None = None
    approve: bool = False


def propose(db,user,g):
    today = j.today()
    rows = db.execute('SELECT * FROM expenses WHERE owner=? AND day BETWEEN ? AND ?',
                      (user['id'],(today-timedelta(days=13)).isoformat(),today.isoformat()))
    totals, repeats = Counter(), Counter()
    previous = spent = 0
    for row in rows:
        n = row['amount']
        if row['day'] < (today-timedelta(days=6)).isoformat():
            previous += n
            continue
        totals[row['category'] or j.classify(row['label'])] += n
        repeats[(row['label'].strip().casefold(),n,row['day'])] += 1
        if row['day']==today.isoformat():
            spent += n
    available = user['cap']-spent
    result = dict(week=sum(totals.values()),previous=previous,available=available,
                  duplicates=sum(n-1 for n in repeats.values() if n>1),
                  trial=bool(db.execute('SELECT 1 FROM trials WHERE owner=?',(user['id'],)).fetchone()),
                  goal=g)
    if not g:
        return result
    days = (date.fromisoformat(g['due'])-today).days+1
    gap = g['target']-g['saved']
    reserve = (gap+days-1)//days if days>0 else 0
    weekly = min(max(0,days),7)*reserve
    suggestions=[]
    for category,total in totals.most_common():
        if category not in ('Shopping','Food','Other') or weekly<=0:
            continue
        saving=min(total//5,weekly)
        if saving:
            suggestions.append(dict(category=category,baseline=total,reduction=saving))
            weekly-=saving
    result.update(days=days,reserve=reserve,spend=max(0,available-reserve),
                  short=max(0,reserve-available),suggestions=suggestions,uncovered=weekly)
    return result


@router.post('/planner')
def planner(body: Decision, request: Request):
    j.require_action(request)
    with closing(j.connect()) as db, db:
        db.execute('BEGIN IMMEDIATE')
        user=member(db,request,body.version)
        prepare(db)
        uid=user['id']
        if body.goal:
            goal=body.goal
            if goal.saved>goal.target or not 0 <= (goal.due-j.today()).days < 3650:
                raise HTTPException(422,'Check your savings and choose a date within ten years from today.')
            g=dict(title=goal.title.strip(),target=int(goal.target*100),saved=int(goal.saved*100),due=goal.due.isoformat())
        else:
            row=db.execute('SELECT title,target,saved,due FROM goals WHERE owner=?',(uid,)).fetchone()
            g=dict(row) if row else None
        result=propose(db,user,g)
        if body.approve:
            if body.goal:
                db.execute('INSERT OR REPLACE INTO goals VALUES(?,?,?,?,?)',(uid,g['title'],g['target'],g['saved'],g['due']))
            else:
                db.execute('DELETE FROM goals WHERE owner=?',(uid,))
                result=propose(db,user,None)
            db.execute('UPDATE users SET revision=? WHERE id=?',(secrets.token_hex(16),uid))
        return result


@router.get('/export')
def export(request: Request):
    with closing(j.connect()) as db:
        data=j.state(db,member(db,request))
    stream=io.StringIO()
    writer=csv.writer(stream)
    writer.writerow(['Date (IST)','Expense','Category','Amount (INR)'])
    for row in data['items']:
        label=row['label']
        if label.lstrip().startswith(('=','+','-','@')) or label.startswith(('\r','\t','\n')):
            label="'"+label
        writer.writerow([row['day'],label,row['category'],row['amount']])
    return Response(stream.getvalue().encode('utf-8-sig'),media_type='text/csv',
                    headers={'Content-Disposition':'attachment; filename="PaisaMitra.csv"'})


@router.post('/sample')
def sample(request: Request,response: Response,profile:int=0):
    from .profiles import setup,PROFILES
    if not 0<=profile<len(PROFILES):raise HTTPException(422,'Unknown sample.')
    j.require_action(request)
    with closing(j.connect()) as db,db:
        db.execute('BEGIN IMMEDIATE')
        prepare(db)
        if j.account(db,request):
            raise HTTPException(409,'Sign out before opening the sample.')
        now=int(time.time())
        for table in ('live_access','goals','expenses','sessions','users'):
            key='id' if table=='users' else 'owner'
            db.execute(f'DELETE FROM {table} WHERE {key} IN (SELECT owner FROM trials WHERE expires<=?)',(now,))
        db.execute('DELETE FROM trials WHERE expires<=?',(now,))
        if db.execute('SELECT COUNT(*) FROM trials').fetchone()[0]>=100:
            raise HTTPException(429,'All sample slots are busy. Try later.')
        uid=db.execute('INSERT INTO users(name,salt,digest,cap,revision) VALUES(?,?,?,200000,?)',
                       ('sample-'+secrets.token_hex(8),secrets.token_bytes(16),secrets.token_bytes(32),secrets.token_hex(16))).lastrowid
        db.executemany('INSERT INTO expenses(owner,label,amount,day,category) VALUES(?,?,?,?,?)',
                       ((uid,*row) for row in expenses(j.today())))
        setup(db,uid,profile,j.today())
        from demo.portfolio import demo
        demo(db,uid,PROFILES[profile][2],PROFILES[profile][3])
        token=secrets.token_urlsafe(32)
        db.execute('INSERT INTO trials VALUES(?,?)',(uid,now+3600))
        db.execute('INSERT INTO sessions VALUES(?,?,?)',(j.fingerprint(token),uid,now+3600))
        response.set_cookie(j.COOKIE,token,max_age=3600,httponly=True,samesite='strict',secure=request.url.scheme=='https')
        return {'ok':True}


class Removal(BaseModel):
    version: str
    password: j.SecretStr = Field(min_length=12,max_length=128)


@router.post('/close')
def close_account(body: Removal, request: Request, response: Response):
    j.require_action(request)
    with closing(j.connect()) as db,db:
        db.execute('BEGIN IMMEDIATE')
        user=member(db,request,body.version)
        digest=j.hashlib.pbkdf2_hmac('sha256',body.password.get_secret_value().encode(),user['salt'],600000)
        if not secrets.compare_digest(digest,user['digest']):
            raise HTTPException(403,'Check your password.')
        prepare(db)
        for table in ('live_access','sessions','expenses','goals','trials'):
            db.execute(f'DELETE FROM {table} WHERE owner=?',(user['id'],))
        db.execute('DELETE FROM users WHERE id=?',(user['id'],))
    response.delete_cookie(j.COOKIE)
    return {'ok':True}
