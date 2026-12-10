-- RetailIQ: Advanced PostgreSQL analytics (synthetic data)
\echo '1. Executive KPIs'
SELECT ROUND(SUM(revenue_cents)/100.0,2) AS net_revenue,
 ROUND(SUM(revenue_cents-cost_cents)/100.0,2) AS gross_profit,
 ROUND(100.0*SUM(revenue_cents-cost_cents)/NULLIF(SUM(revenue_cents),0),2) AS gross_margin_pct,
 (SELECT COUNT(*) FROM orders WHERE status='Delivered') AS delivered_orders
FROM fact_sales;

\echo '2. Monthly growth'
WITH monthly AS (
 SELECT DATE_TRUNC('month',order_date)::date AS month, SUM(revenue_cents)/100.0 AS revenue
 FROM fact_sales GROUP BY 1
), growth AS (
 SELECT *, LAG(revenue) OVER (ORDER BY month) AS previous_revenue FROM monthly
)
SELECT month, ROUND(revenue,2) AS revenue, ROUND(previous_revenue,2) AS previous_revenue,
 ROUND(100.0*(revenue-previous_revenue)/NULLIF(previous_revenue,0),2) AS mom_growth_pct
FROM growth ORDER BY month;

\echo '3. Cumulative revenue'
WITH monthly AS (
 SELECT DATE_TRUNC('month',order_date)::date AS month, SUM(revenue_cents)/100.0 AS revenue
 FROM fact_sales GROUP BY 1
)
SELECT month, ROUND(revenue,2) AS monthly_revenue,
 ROUND(SUM(revenue) OVER (ORDER BY month ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW),2) AS cumulative_revenue
FROM monthly ORDER BY month;

\echo '4. Top three product ranks by market'
WITH product_sales AS (
 SELECT c.country,p.product_id,p.product_name,SUM(s.revenue_cents)/100.0 AS revenue
 FROM fact_sales s JOIN customers c USING(customer_id) JOIN products p USING(product_id)
 GROUP BY c.country,p.product_id,p.product_name
), ranked AS (
 SELECT *,DENSE_RANK() OVER(PARTITION BY country ORDER BY revenue DESC) AS product_rank FROM product_sales
)
SELECT country,product_name,ROUND(revenue,2) AS revenue,product_rank
FROM ranked WHERE product_rank<=3 ORDER BY country,product_rank,product_name;

\echo '5. Market contribution'
WITH markets AS (
 SELECT c.country,SUM(s.revenue_cents)/100.0 AS revenue
 FROM fact_sales s JOIN customers c USING(customer_id) GROUP BY c.country
)
SELECT country,ROUND(revenue,2) AS revenue,
 ROUND(100.0*revenue/NULLIF(SUM(revenue) OVER(),0),2) AS revenue_share_pct,
 RANK() OVER(ORDER BY revenue DESC) AS market_rank FROM markets ORDER BY market_rank;

\echo '6. Top ten customers by delivered-order spending'
WITH spending AS (
 SELECT customer_id,COUNT(DISTINCT order_id) AS total_orders,SUM(revenue_cents)/100.0 AS total_spend
 FROM fact_sales WHERE status='Delivered' GROUP BY customer_id
)
SELECT customer_id,total_orders,ROUND(total_spend,2) AS total_spend,
 ROW_NUMBER() OVER(ORDER BY total_spend DESC,customer_id) AS customer_rank
FROM spending ORDER BY customer_rank LIMIT 10;

\echo '7. Operational performance by market'
SELECT c.country,COUNT(*) AS total_orders,
 COUNT(*) FILTER(WHERE o.status='Delivered') AS delivered,
 ROUND(100.0*COUNT(*) FILTER(WHERE o.status='Returned')/COUNT(*),2) AS return_rate_pct,
 ROUND(100.0*COUNT(*) FILTER(WHERE o.status='Cancelled')/COUNT(*),2) AS cancellation_rate_pct
FROM orders o JOIN customers c USING(customer_id) GROUP BY c.country ORDER BY total_orders DESC;

\echo '8. Query execution plan'
EXPLAIN (ANALYZE, BUFFERS)
SELECT customer_id,COUNT(*) AS total_orders FROM orders
WHERE order_date>=DATE '2026-01-01' GROUP BY customer_id;
