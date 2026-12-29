"""Fictional portfolio fixtures for isolated demonstrations."""
def demo(db, owner, income, cash):
    rows = {
        'Account': [('Salary account',cash*7//10),('Savings',cash//5),('Cash',cash//20),('Wallet',cash//20)],
        'Monthly income': [('Primary',income*8//10),('Freelance',income*15//100),('Other',income//20)],
        'Goal': [('Emergency fund',60000,18000),('Travel',15000,6000),('Laptop',55000,23000),('Festival',8000,3500),('Course',12000,4000)],
        'Debt': [('Education',45000,2500),('Appliance',12000,800),('Phone',6000,500)],
        'Monthly limit': [('Food',income//8),('Shopping',income//10),('Transport',income//12)],
        'Subscription': [('Music',99),('Fitness',500),('Streaming',299),('Storage',129),('Books',149),('Learning',450)]
    }
    for kind, entries in rows.items():
        for name, amount, *extra in entries:
            db.execute('INSERT INTO portfolio(owner,kind,name,amount,progress) VALUES(?,?,?,?,?)',
                       (owner,kind,name,amount*100,extra[0]*100 if extra else 0))
