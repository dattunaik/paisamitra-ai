"""Payday projection. Monetary amounts in this module are integer paise."""
from collections import Counter
from datetime import date, timedelta
from calendar import monthrange

def repeat(day, cadence, offset):
    if cadence == 'weekly':
        return day + timedelta(days=7*offset)
    if cadence == 'monthly':
        year, month = divmod(day.year*12+day.month-1+offset,12)
        return date(year,month+1,min(day.day,monthrange(year,month+1)[1]))
    return day

def forecast(plan, today, journal_delta=0):
    if plan.get('opening') is None:
        return None
    start=date.fromisoformat(plan['start'])
    end=date.fromisoformat(plan['payday'])
    if end<=today or start>today:
        return None
    days=(end-today).days
    events={}
    for e in plan['events']:
        if e['kind'] in ('goal','pending') or e.get('paused'):
            continue
        first=date.fromisoformat(e['date'])
        for i in range(64):
            when=repeat(first,e['repeat'],i)
            if when>=end:break
            if when>=start:
                events.setdefault(when,[]).append(e)
            if e['repeat']=='once':break
    balance=plan['opening']-journal_delta
    lines=[]
    for i in range((end-start).days):
        d=start+timedelta(days=i)
        bills=events.get(d,[])
        due=sum(x['amount'] for x in bills if x['kind']=='bill')
        income=sum(x['amount'] for x in bills if x['kind'] in ('income','refund'))
        balance-=due+plan['daily']
        low=balance
        balance+=income
        if d>=today:
            lines.append(dict(date=d.isoformat(),bills=due,income=income,low=low,close=balance,
                              labels=[x['name'] for x in bills]))
    floor=plan['buffer']+sum(e['amount'] for e in plan['events'] if e['kind']=='goal' and not e.get('paused'))
    held=sum(a['amount'] for a in plan.get('actions',[]) if a['status']=='reserved')
    floor+=held
    n=min(range(days),key=lambda i:lines[i]['low'])
    return dict(held=held,days=days,rows=lines,floor=floor,minimum=lines[n]['low'],lowDate=lines[n]['date'],
                cap=max(0,lines[n]['low']-floor),delta=journal_delta,ending=balance,
                gap=max(0,floor-lines[n]['low']))

def compare(projection,price,when):
    after=[r for r in projection['rows'] if r['date']>=when]
    before=[r for r in projection['rows'] if r['date']<when]
    floor=projection['floor']
    spare=min(r['low'] for r in after)-floor
    return dict(price=price,date=when,ceiling=max(0,spare),difference=spare-price,
                prior=any(r['low']<floor for r in before),ending=projection['ending']-price)

def insights(items,today):
    weeks=[Counter(),Counter()]
    hits=Counter()
    dates={}
    for item in items:
        day=date.fromisoformat(item['day'])
        age=(today-day).days
        cat=item['category']
        amount=int(item['amount'].replace('.',''))
        if 0<=age<14:weeks[age//7][cat]+=amount
        label=item['label'].casefold().strip()
        dates.setdefault((label,amount),set()).add(day)
        hits[label,amount,str(day)]+=1
    recurrent=[]
    for (label,amount),days in dates.items():
        ordered=sorted(days)
        if len(days)>=3:
            gaps=[(b-a).days for a,b in zip(ordered,ordered[1:])]
            if all(6<=g<=8 for g in gaps[-2:]) or all(27<=g<=32 for g in gaps[-2:]):
                recurrent.append(dict(name=label,amount=amount,last=str(ordered[-1])))
    return dict(week=weeks[0],previous=weeks[1],recurring=recurrent[:10],
                duplicates=[dict(name=k[0],amount=k[1],date=k[2],count=v) for k,v in hits.items() if v>1][:20])
