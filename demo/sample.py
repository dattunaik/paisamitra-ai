import random
from datetime import timedelta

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
    for offset in range(182,29,-1):
        day = (date - timedelta(days=offset)).isoformat()
        for label, amount, category in rng.sample(WEEK[offset % 7], 2):
            yield label, amount*100, day, category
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


