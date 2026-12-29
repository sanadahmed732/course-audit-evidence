-- A few rows for the tables of tables.sql. Run it once, straight after tables.sql.
\set QUIET on
\set ON_ERROR_STOP on
BEGIN;
INSERT INTO sales.customers (card, name, phone) VALUES ('C01', 'Mona', '010-0009'), ('C02', 'Karim', '010-0002');
INSERT INTO sales.products (name, unit) VALUES ('Rice', 'kg'), ('Oil', 'bottle');
INSERT INTO sales.orders (order_id, customer_id, ordered_on) VALUES (1, 1, '2026-12-01');
INSERT INTO sales.lines (order_id, product_id, quantity, price) VALUES (1, 1, 5, 30.00), (1, 2, 2, 75.00);
COMMIT;
\echo order 1 has 2 lines
