from pathlib import Path
import random, csv, sqlite3, datetime as dt
R=Path(__file__).resolve().parents[1]; D=R/'data'; D.mkdir(exist_ok=True)
r=random.Random(42)
def write(name, cols, rows):
    with (D/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f); w.writerow(cols); w.writerows(rows)
    return cols,rows
markets=['Germany','France','Netherlands','Austria','Spain']; cats=['Electronics','Home','Sports','Fashion','Beauty']
customers=[(i,r.choices(markets,[40,22,15,10,13])[0]) for i in range(1,8001)]
products=[]
for i in range(1,101):
    c=cats[(i-1)%5]; price=r.randint(15,250)*100; products.append((i,f'{c} item {i:03}',c,price,round(price*r.uniform(.48,.78))))
start=dt.date(2024,1,1); end=dt.date(2026,11,30); days=(end-start).days+1
calendar=[((start+dt.timedelta(days=i)).isoformat(),(start+dt.timedelta(days=i)).year,(start+dt.timedelta(days=i)).strftime('%Y-%m')) for i in range(days)]
orders=[]; lines=[]
for i in range(1,40001):
    while True:
        day=start+dt.timedelta(days=r.randrange(days)); weight=(.65+.15*(day.year-2024))*(1.6 if day.month in (11,12) else 1)
        if r.random()<weight/1.6: break
    customer=r.choice(customers); status=r.choices(['Delivered','Returned','Cancelled'],[89,7,4])[0]; channel=r.choice(['Web','Mobile','Marketplace']); promised=r.randint(3,6); actual=max(1,promised+r.choices([-2,-1,0,1,2,4],[15,25,35,12,8,5])[0]) if status!='Cancelled' else None
    orders.append((i,customer[0],day.isoformat(),status,channel,promised,actual))
    for j in range(r.randint(1,3)):
        p=r.choice(products); qty=r.choices([1,2,3],[75,20,5])[0]; discount=r.choice([0,0,0,5,10,20]); gross=p[3]*qty; net=gross*(100-discount)//100 if status=='Delivered' else 0; cost=p[4]*qty if status=='Delivered' else 0
        lines.append((len(lines)+1,i,p[0],qty,discount,net,cost))
tables={'customers':write('customers',['customer_id','country'],customers),'products':write('products',['product_id','product_name','category','list_price_cents','unit_cost_cents'],products),'calendar':write('calendar',['date','year','month'],calendar),'orders':write('orders',['order_id','customer_id','order_date','status','channel','promised_days','actual_days'],orders),'order_lines':write('order_lines',['line_id','order_id','product_id','quantity','discount_pct','revenue_cents','cost_cents'],lines)}
with sqlite3.connect(D/'retailiq.sqlite') as db:
    db.executescript((R/'sql/schema.sql').read_text())
    for name,(cols,rows) in tables.items(): db.executemany(f'INSERT INTO {name} VALUES ({",".join("?" for _ in cols)})',rows)
    db.executescript((R/'sql/views.sql').read_text())
    for name in ['fact_sales','fact_orders']:
        cur=db.execute('SELECT * FROM '+name); write(name,[x[0] for x in cur.description],cur.fetchall())
    assert db.execute('PRAGMA foreign_key_check').fetchall()==[]
    assert db.execute('SELECT count(*) FROM orders').fetchone()[0]==40000
    assert db.execute('SELECT sum(revenue_cents) FROM order_lines').fetchone()==db.execute('SELECT sum(revenue_cents) FROM fact_sales').fetchone()
    print('Orders, lines, revenue EUR, gross profit EUR:',db.execute('SELECT count(distinct order_id),count(*),sum(revenue_cents)/100.0,sum(revenue_cents-cost_cents)/100.0 FROM fact_sales').fetchone())
