-- Moves the four tables of third normal form into the tables of tables.sql. You can run this file as often as you like.
-- The customers and the products get a number of ours. The JOIN finds the number again by the card and by the name.
\set QUIET on
\set ON_ERROR_STOP on
BEGIN;
TRUNCATE sales.customers, sales.orders, sales.products, sales.lines RESTART IDENTITY;
INSERT INTO sales.customers (card, name, phone) SELECT card, customer, phone FROM old.customers ORDER BY card;
INSERT INTO sales.products (name, unit) SELECT product, unit FROM old.products ORDER BY product;
INSERT INTO sales.orders (order_id, customer_id, ordered_on)
SELECT o.order_id, c.customer_id, o.ordered_on
FROM old.orders AS o
JOIN sales.customers AS c ON c.card = o.card;
INSERT INTO sales.lines (order_id, product_id, quantity, price)
SELECT l.order_id, p.product_id, l.quantity, l.price
FROM old.lines AS l
JOIN sales.products AS p ON p.name = l.product;
COMMIT;
\echo the sheet is in sales now
