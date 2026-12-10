PRAGMA foreign_keys=ON;
DROP VIEW IF EXISTS fact_sales; DROP VIEW IF EXISTS fact_orders;
DROP TABLE IF EXISTS order_lines; DROP TABLE IF EXISTS orders; DROP TABLE IF EXISTS customers; DROP TABLE IF EXISTS products; DROP TABLE IF EXISTS calendar;
CREATE TABLE customers(customer_id INTEGER PRIMARY KEY,country TEXT NOT NULL);
CREATE TABLE products(product_id INTEGER PRIMARY KEY,product_name TEXT,category TEXT,list_price_cents INTEGER,unit_cost_cents INTEGER);
CREATE TABLE calendar(date TEXT PRIMARY KEY,year INTEGER,month TEXT);
CREATE TABLE orders(order_id INTEGER PRIMARY KEY,customer_id INTEGER REFERENCES customers(customer_id),order_date TEXT REFERENCES calendar(date),status TEXT,channel TEXT,promised_days INTEGER,actual_days INTEGER);
CREATE TABLE order_lines(line_id INTEGER PRIMARY KEY,order_id INTEGER REFERENCES orders(order_id),product_id INTEGER REFERENCES products(product_id),quantity INTEGER,discount_pct INTEGER,revenue_cents INTEGER,cost_cents INTEGER);
