SET client_min_messages=warning;
DROP SCHEMA IF EXISTS sales CASCADE;
CREATE SCHEMA sales;
CREATE TABLE sales.customers (customer_id integer PRIMARY KEY, name text NOT NULL, card text UNIQUE, joined_on date NOT NULL);
CREATE TABLE sales.orders (order_id integer PRIMARY KEY, customer_id integer NOT NULL REFERENCES sales.customers,
    ordered_on date NOT NULL, amount numeric(10,2) NOT NULL CHECK (amount > 0), paid boolean NOT NULL DEFAULT false);
CREATE TABLE sales.lines (line_id integer PRIMARY KEY, order_id integer NOT NULL, product text NOT NULL, region text,
    amount numeric(10,2) NOT NULL CHECK (amount > 0));

INSERT INTO sales.customers (customer_id,name,card,joined_on) VALUES
    ('1', 'Mona', '00017', '2026-11-02'),
    ('2', 'Karim', '00023', '2026-11-15'),
    ('3', 'Salma', NULL, '2026-12-01'),
    ('4', 'Omar', '00031', '2026-12-03'),
    ('5', 'nour', '00042', '2026-12-04'),
    ('6', 'Hany ', NULL, '2026-12-06'),
    ('7', 'Laila', '00058', '2026-12-10'),
    ('8', 'Omar', '00064', '2026-12-14');

INSERT INTO sales.orders (order_id,customer_id,ordered_on,amount,paid) VALUES
    ('1', '1', '2026-12-01', '250.00', true),
    ('2', '1', '2026-12-05', '99.50', false),
    ('3', '2', '2026-12-07', '480.00', false),
    ('4', '3', '2026-12-09', '75.00', true),
    ('5', '4', '2026-12-09', '1250.00', true),
    ('6', '2', '2026-12-11', '60.00', false),
    ('7', '7', '2026-12-12', '480.00', true),
    ('8', '1', '2026-12-14', '320.00', false),
    ('9', '5', '2026-12-15', '99.50', true),
    ('10', '4', '2026-12-16', '700.00', false),
    ('11', '3', '2026-12-18', '45.00', true),
    ('12', '2', '2026-11-28', '510.00', true);

INSERT INTO sales.lines (line_id,order_id,product,region,amount) VALUES
    ('1', '1', 'Rice', 'Cairo', '150.00'),
    ('2', '1', 'Oil', 'Cairo', '100.00'),
    ('3', '2', 'Tea', 'Cairo', '99.50'),
    ('4', '3', 'Rice', 'Tanta', '300.00'),
    ('5', '3', 'Oil', 'Tanta', '180.00'),
    ('6', '4', 'Tea', 'Alex', '75.00'),
    ('7', '5', 'Rice', 'Alex', '900.00'),
    ('8', '5', 'Oil', 'Alex', '350.00'),
    ('9', '6', 'Tea', 'Tanta', '60.00'),
    ('10', '7', 'Rice', NULL, '480.00'),
    ('11', '8', 'Oil', 'Cairo', '320.00'),
    ('12', '9', 'Tea', NULL, '99.50'),
    ('13', '10', 'Rice', 'Alex', '450.00'),
    ('14', '10', 'Oil', 'Cairo', '250.00'),
    ('15', '11', 'Tea', 'Alex', '45.00'),
    ('16', '12', 'Rice', 'Tanta', '300.00'),
    ('17', '12', 'Tea', 'Tanta', '210.00');

GRANT USAGE ON SCHEMA sales TO shop;
GRANT SELECT ON ALL TABLES IN SCHEMA sales TO shop;
ALTER DEFAULT PRIVILEGES IN SCHEMA sales GRANT SELECT ON TABLES TO shop;
