"""Temporary local demo database. Run python -m demo.run from the project folder."""
from contextlib import closing
from datetime import timedelta
from pathlib import Path
import random
import secrets
from tempfile import TemporaryDirectory
import uvicorn
from fastapi.testclient import TestClient
from backend.database import journal
from backend.main import app

from demo.sample import expenses

def start():
    with TemporaryDirectory() as folder:
        journal.DB = Path(folder)/'sample.sqlite3'
        password = secrets.token_urlsafe(15)
        with TestClient(app,headers={'X-Paisa':'1'}) as client:
            client.post('/journal/access',json=dict(name='mitra_demo',password=password,mode='register')).raise_for_status()
        with closing(journal.connect()) as db, db:
            db.execute('BEGIN')
            uid = db.execute("SELECT id FROM users WHERE name='mitra_demo'").fetchone()[0]
            db.execute("UPDATE users SET cap=200000 WHERE id=?",(uid,))
            db.executemany("INSERT INTO expenses(owner,label,amount,day,category) VALUES(?,?,?,?,?)",
                           ((uid,*row) for row in expenses(journal.today())))
        print("Fictional demo | http://127.0.0.1:8010 | Sign in with mitra_demo",flush=True)
        print("Temporary password:",password,flush=True)
        uvicorn.run(app,host='127.0.0.1',port=8010)


if __name__ == '__main__':
    start()
