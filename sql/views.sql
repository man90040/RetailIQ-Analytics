CREATE VIEW fact_sales AS SELECT l.*,o.customer_id,o.order_date,o.status,o.channel FROM order_lines l JOIN orders o USING(order_id);
CREATE VIEW fact_orders AS SELECT * FROM orders;
