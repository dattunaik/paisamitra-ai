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

WEEK = [
    [('Breakfast',85,'Food'),('Metro pass',120,'Transport'),('Fresh vegetables',270,'Groceries'),('Cafe lunch',315,'Food')],
    [('Bookshop',650,'Shopping'),('Pharmacy',245,'Other'),('Dinner',385,'Food'),('Cab',210,'Transport')],
    [('Milk',65,'Groceries'),('Coffee',75,'Food'),('Bus',40,'Transport'),('Lunch',180,'Food')],
    [('Broadband bill',899,'Bills'),('Petrol',600,'Transport'),('Biryani',320,'Food'),('Fruit market',175,'Groceries')],
    [('Supermarket',510,'Groceries'),('Breakfast',80,'Food'),('Metro',60,'Transport'),('Tea',25,'Food')],
    [('Sneakers',950,'Shopping'),('Auto ride',105,'Transport'),('Dinner',245,'Food'),('Laundry',125,'Other')],
    [('Mobile recharge',299,'Bills'),('Dosa',85,'Food'),('Parking',40,'Transport'),('Bakery',110,'Food')]
]


def expenses(date):
    rng = random.Random(2712)
    for offset in range(29,-1,-1):
        day = (date - timedelta(days=offset)).isoformat()
        if offset < 7:
            rows = WEEK[offset]
        else:
            rows = [(rng.choice(['Breakfast','Coffee','Dosa']),rng.randrange(40,130,5),'Food'),
                    (rng.choice(['Metro','Bus','Auto']),rng.randrange(30,155,5),'Transport'),
                    (rng.choice(['Lunch','Dinner']),rng.randrange(120,345,5),'Food')]
            label, category = [('Vegetables','Groceries'),('Pharmacy','Other'),
                               ('Bookshop','Shopping'),('Groceries','Groceries'),
                               ('Fuel','Transport')][offset % 5]
            rows.append((label,rng.randrange(90,690,10),category))
            if offset == 15:
                rows[-1] = ('Electricity bill',1425,'Bills')
        for label, rupees, category in rows:
            yield label, rupees*100, day, category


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
