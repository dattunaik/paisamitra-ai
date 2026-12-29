"""Personal planning records, independent of the confirmed cash-flow ledger."""
from contextlib import closing
from typing import Literal
from fastapi import APIRouter, Request
from pydantic import Field
from backend.database import journal as j
from .studio import Payload, user, require

router = APIRouter(prefix='/api/v4')


class Record(Payload):
    kind: Literal['Account','Monthly income','Goal','Debt','Monthly limit','Subscription']
    name: str = Field(min_length=1, max_length=55)
    amount: int = Field(gt=0, le=9999999999, strict=True)
    progress: int = Field(default=0, ge=0, le=9999999999, strict=True)


@router.get('/records')
def records(request: Request):
    with closing(j.connect()) as db:
        uid = user(db,request)['id']
        return [dict(r) for r in db.execute('SELECT id,kind,name,amount,progress FROM portfolio WHERE owner=? ORDER BY id',(uid,))]


@router.post('/records')
def save(record: Record, request: Request):
    j.require_action(request)
    with closing(j.connect()) as db, db:
        db.execute('BEGIN IMMEDIATE')
        uid = user(db,request)['id']
        require(record.progress <= record.amount and (record.kind in ('Goal','Debt') or not record.progress),'Check the second amount.')
        if record.kind=='Monthly limit':
            require(record.name in j.RULES,'Choose a journal category.')
        require(db.execute('SELECT count(*) FROM portfolio WHERE owner=?',(uid,)).fetchone()[0]<500 or
                db.execute('SELECT 1 FROM portfolio WHERE owner=? AND kind=? AND name=?',(uid,record.kind,record.name)).fetchone(),'Remove an entry first.')
        db.execute('''INSERT INTO portfolio(owner,kind,name,amount,progress) VALUES(?,?,?,?,?)
          ON CONFLICT(owner,kind,name) DO UPDATE SET amount=excluded.amount,progress=excluded.progress''',
                   (uid,record.kind,record.name,record.amount,record.progress))
        return {'ok': True}


@router.post('/remove/{key}')
def remove(key:int, request: Request):
    j.require_action(request)
    with closing(j.connect()) as db, db:
        uid = user(db,request)['id']
        require(db.execute('DELETE FROM portfolio WHERE owner=? AND id=?',(uid,key)).rowcount,'Record unavailable.',404)
        return {'ok':True}
