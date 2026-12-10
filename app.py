from pathlib import Path
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st
st.set_page_config(page_title='RetailIQ | Business Intelligence',layout='wide')
ROOT=Path(__file__).resolve().parent
@st.cache_data
def load(version):
    with sqlite3.connect(ROOT/'data/retailiq.sqlite') as db:
        s=pd.read_sql_query('SELECT s.*, c.country,p.category,p.product_name FROM fact_sales s JOIN customers c USING(customer_id) JOIN products p USING(product_id)',db)
        o=pd.read_sql_query('SELECT o.*,c.country FROM orders o JOIN customers c USING(customer_id)',db)
    for d in (s,o): d['order_date']=pd.to_datetime(d.order_date)
    s['revenue']=s.revenue_cents/100; s['profit']=(s.revenue_cents-s.cost_cents)/100
    return s,o
sales,orders=load((ROOT/'data/retailiq.sqlite').stat().st_mtime)
st.title('RetailIQ | European retail intelligence')
st.caption('Synthetic business case • EUR • Data through November 2026')
st.sidebar.header('Report filters')
markets=st.sidebar.multiselect('Markets',sorted(sales.country.unique()),default=sorted(sales.country.unique()))
channels=st.sidebar.multiselect('Channels',sorted(orders.channel.unique()),default=sorted(orders.channel.unique()))
period=st.sidebar.date_input('Reporting period',value=(orders.order_date.min().date(),orders.order_date.max().date()),min_value=orders.order_date.min().date(),max_value=orders.order_date.max().date())
if len(period)!=2: st.stop()
start,end=map(pd.Timestamp,period)
def subset(d,a,b): return d[d.country.isin(markets)&d.channel.isin(channels)&d.order_date.between(a,b)].copy()
s=subset(sales,start,end); o=subset(orders,start,end)
if o.empty: st.warning('No orders match the selected filters.'); st.stop()
rev=s.revenue.sum(); profit=s.profit.sum(); delivered=o[o.status=='Delivered']
pa,pb=start-pd.DateOffset(years=1),end-pd.DateOffset(years=1)
prev=subset(sales,pa,pb).revenue.sum(); comparable=pa>=orders.order_date.min() and pb<=orders.order_date.max() and prev!=0
for col,label,value,delta in zip(st.columns(4),['Net revenue','Gross profit','Delivered orders','Gross margin'],[f'€{rev:,.0f}',f'€{profit:,.0f}',f'{len(delivered):,}',f'{profit/rev:.1%}' if rev else '—'],[f'{rev/prev-1:+.1%} YoY' if comparable else None,None,None,None]): col.metric(label,value,delta)
st.caption('YoY shown only when the complete prior-year comparison period exists.')
def chart(fig):
    fig.update_layout(height=370,margin=dict(l=20,r=20,t=45,b=20),colorway=['#0d9488','#2563eb','#f59e0b','#64748b'])
    st.plotly_chart(fig,width="stretch")
a,b,c,d=st.tabs(['Executive overview','Product intelligence','Customer intelligence','Operations'])
with a:
    monthly=s.groupby(s.order_date.dt.to_period('M').astype(str))[['revenue','profit']].sum().reset_index().rename(columns={'order_date':'Month'})
    chart(px.line(monthly,x='Month',y=['revenue','profit'],markers=True,title='Monthly revenue and gross profit',labels={'value':'EUR','variable':'Metric'}))
    region=s.groupby('country',as_index=False).revenue.sum().sort_values('revenue')
    chart(px.bar(region,x='revenue',y='country',orientation='h',title='Revenue by market',labels={'revenue':'Revenue (EUR)','country':'Market'}))
    if rev>0 and not region.empty:
        top=region.iloc[-1]; st.info(f"{top.country} contributes {top.revenue/rev:.1%} of selected revenue. Investigate concentration risk and market demand.")
    st.download_button('Download filtered sales CSV',s.to_csv(index=False),'retailiq_sales.csv','text/csv')
with b:
    cat=s.groupby('category',as_index=False)[['revenue','profit']].sum(); cat['margin_pct']=100*cat.profit/cat.revenue.where(cat.revenue!=0)
    chart(px.bar(cat,x='category',y=['revenue','profit'],barmode='group',title='Category revenue vs gross profit',labels={'value':'EUR'}))
    st.dataframe(cat.sort_values('profit',ascending=False),width="stretch",hide_index=True)
    if not cat.empty: st.info(f"Highest gross profit: {cat.loc[cat.profit.idxmax(),'category']}. Compare margins before prioritising growth.")
    st.dataframe(s.groupby('product_name')[['revenue','profit']].sum().sort_values('profit',ascending=False).head(15),width="stretch")
with c:
    freq=delivered.groupby('customer_id').agg(last=('order_date','max'),frequency=('order_id','nunique'))
    money=s[s.status=='Delivered'].groupby('customer_id').revenue.sum()
    rfm=freq.join(money.rename('monetary')).fillna({'monetary':0}); rfm['recency']=(end-rfm['last']).dt.days
    st.metric('Repeat customer rate',f'{(rfm.frequency>1).mean():.1%}' if len(rfm) else '—')
    if len(rfm):
        rfm['segment']='Regular'; rfm.loc[rfm.recency>90,'segment']='At risk'; rfm.loc[(rfm.recency<=90)&(rfm.frequency>=3)&(rfm.monetary>=rfm.monetary.median()),'segment']='High value'; rfm.loc[(rfm.recency<=30)&(rfm.frequency==1),'segment']='Recent single purchase'
        counts=rfm.segment.value_counts().rename_axis('segment').reset_index(name='customers'); chart(px.bar(counts,x='segment',y='customers',title='Rule-based RFM customer segments'))
        st.caption('Delivered orders in selected period only. Recency measured at period end; high value uses median spend and at least three orders. Not lifetime segmentation.')
        st.dataframe(rfm.sort_values('monetary',ascending=False).head(20),width="stretch")
        st.download_button('Download customer segments',rfm.to_csv(),'retailiq_rfm.csv','text/csv')
with d:
    shipped=o[o.actual_days.notna()].copy(); shipped['late']=shipped.actual_days>shipped.promised_days
    cols=st.columns(3)
    cols[0].metric('Return rate',f'{o.status.eq("Returned").mean():.2%}'); cols[1].metric('Cancellation rate',f'{o.status.eq("Cancelled").mean():.2%}'); cols[2].metric('Late shipment rate',f'{shipped.late.mean():.2%}' if len(shipped) else '—')
    status=o.status.value_counts().rename_axis('status').reset_index(name='orders'); chart(px.pie(status,names='status',values='orders',hole=.55,title='Order outcomes'))
    rates=o.assign(returned=o.status.eq('Returned'),cancelled=o.status.eq('Cancelled')).groupby('country')[['returned','cancelled']].mean().mul(100).reset_index()
    chart(px.bar(rates,x='country',y=['returned','cancelled'],barmode='group',title='Return and cancellation rates by market',labels={'value':'Percent'}))
    st.dataframe(shipped.groupby('channel').late.agg(['mean','count']).rename(columns={'mean':'Late fraction','count':'Shipments'}),width="stretch")
