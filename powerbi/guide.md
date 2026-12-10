# Power BI Desktop implementation
Windows required for this guide. Import calendar.csv, customers.csv, products.csv, fact_sales.csv, fact_orders.csv from data/ using Get Data > Text/CSV. Do not import orders or order_lines into this model. Set date and order_date to Date, IDs and cents to whole numbers. Mark calendar as date table using date. Create single-direction one-to-many relationships: calendar[date] to both facts[order_date], customers[customer_id] to both facts[customer_id], products[product_id] to fact_sales[product_id]. No fact-to-fact relationship. Product filters do not affect order-level measures; keep product slicers on product page only.

Create measures using Modeling > New measure, one at a time:
```dax
Revenue = DIVIDE(SUM(fact_sales[revenue_cents]),100)
Gross Profit = [Revenue] - DIVIDE(SUM(fact_sales[cost_cents]),100)
Gross Margin = DIVIDE([Gross Profit],[Revenue])
Delivered Orders = CALCULATE(DISTINCTCOUNT(fact_orders[order_id]),fact_orders[status]="Delivered")
Revenue PY = CALCULATE([Revenue],DATEADD(calendar[date],-1,YEAR))
Revenue YoY = DIVIDE([Revenue]-[Revenue PY],[Revenue PY])
Shipped Orders = COUNT(fact_orders[actual_days])
Late Orders = COUNTROWS(FILTER(fact_orders,NOT ISBLANK(fact_orders[actual_days]) && fact_orders[actual_days]>fact_orders[promised_days]))
Late Rate = DIVIDE([Late Orders],[Shipped Orders])
Active Customers = CALCULATE(DISTINCTCOUNT(fact_orders[customer_id]),fact_orders[status]="Delivered")
Repeat Customers = COUNTROWS(FILTER(VALUES(customers[customer_id]),CALCULATE([Delivered Orders])>1))
Repeat Rate = DIVIDE([Repeat Customers],[Active Customers])
```
Format revenue/profit as EUR and rates as percentages. Compare Jan–Nov 2026 with Jan–Nov 2025, not full years.
Pages: Executive (four KPI cards, month revenue line, country bars); Products (category revenue and margin, product matrix); Customers (active/repeat cards, country bars); Regional (country revenue and delivered orders); Operations (late rate, status counts, channel bars); Trends (monthly revenue and prior-year revenue, findings text). Use year and country slicers; category slicer only on Products. Save as RetailIQ.pbix or PBIP where supported. Verify totals against reports/results.md. No PBIX is supplied; this guide is the build specification.
