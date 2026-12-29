"""Fictional, relative-date fixtures. Values below in rupees."""
from datetime import timedelta

PROFILES = [
 ('Asha','Salaried employee',50000,18000,10,400,2000,'Rent',9000,'Weekend trip',5000,100),
 ('Kabir','Young professional',65000,32000,15,500,5000,'Rent and EMI',12000,'New phone',11000,135),
 ('Meera & Jay','Couple',85000,41000,18,750,6500,'Home loan',15000,'Holiday',7500,160),
 ('Tara','Freelancer',42000,14500,12,450,3000,'Studio rent',4500,'Camera lens',4500,85),
 ('Arun','Student',12000,5200,14,180,500,'Hostel fee',1200,'Concert',1200,35),
 ('Nisha','Family',90000,44000,20,850,6000,'School fees',14500,'Festival',8000,180),
]

def catalog():
    return [dict(name=r[0],role=r[1],income=r[2],idea=r[9],price=r[10]) for r in PROFILES]

def setup(db,uid,index,today):
    from .studio import seed,total,persist
    _,_,_,cash,days,daily,buffer,bill,rent,_,_,scale=PROFILES[index]
    u=db.execute('SELECT * FROM users WHERE id=?',(uid,)).fetchone()
    db.execute('UPDATE expenses SET amount=amount*?/100 WHERE owner=?',(scale,uid))
    db.execute('UPDATE users SET cap=? WHERE id=?',(scale*2000,uid))
    p=seed(True)
    p.update(profile=index,opening=cash*100,daily=daily*100,buffer=buffer*100,
             payday=str(today+timedelta(days=days)),baseline=total(db,u))
    p['events'][0].update(name=bill,amount=rent*100)
    p['events'][1].update(name='Client invoice' if index==3 else 'Reimbursement',amount=100000*scale//100)
    persist(db,u,p)
