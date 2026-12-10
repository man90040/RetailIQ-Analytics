-- Monthly revenue and year-over-year growth (calendar months with sales)
WITH monthly AS (SELECT substr(order_date,1,7) AS month,SUM(revenue_cents)/100.0 AS revenue FROM fact_sales GROUP BY 1), comparison AS (SELECT *,LAG(revenue,12) OVER(ORDER BY month) AS prior FROM monthly) SELECT *,ROUND(100*(revenue-prior)/NULLIF(prior,0),2) AS yoy_pct FROM comparison;
-- Market performance
SELECT country,SUM(revenue_cents)/100.0 AS revenue,COUNT(DISTINCT CASE WHEN status='Delivered' THEN order_id END) AS delivered_orders FROM fact_sales JOIN customers USING(customer_id) GROUP BY country ORDER BY revenue DESC;
-- Product gross margin
SELECT category,SUM(revenue_cents)/100.0 AS revenue,100.0*SUM(revenue_cents-cost_cents)/NULLIF(SUM(revenue_cents),0) AS margin_pct FROM fact_sales JOIN products USING(product_id) GROUP BY category;
-- Logistics: order grain prevents duplicated orders
SELECT channel,COUNT(*) AS shipped_orders,100.0*AVG(CASE WHEN actual_days>promised_days THEN 1.0 ELSE 0.0 END) AS late_pct FROM orders WHERE actual_days IS NOT NULL GROUP BY channel;
-- RFM as of 2026-12-01; delivered orders only
SELECT customer_id,CAST(julianday('2026-12-01')-julianday(MAX(order_date)) AS INTEGER) AS recency_days,COUNT(DISTINCT order_id) AS frequency,SUM(revenue_cents)/100.0 AS monetary FROM fact_sales WHERE status='Delivered' GROUP BY customer_id;
