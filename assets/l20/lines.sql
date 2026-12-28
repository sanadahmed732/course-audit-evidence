-- What is inside each order: the product, and the region it went to. You can run this file as often as you like.
-- The lines of an order add up to the amount of that order. Sometimes nobody wrote the region.
-- order_id has no foreign key, so that fill.sql of lecture eighteen can still empty the orders and fill them again.
DROP TABLE IF EXISTS sales.lines;
CREATE TABLE sales.lines (
    line_id integer PRIMARY KEY,
    order_id integer NOT NULL,
    product text NOT NULL,
    region text,
    amount numeric(10,2) NOT NULL CHECK (amount > 0)
);
INSERT INTO sales.lines (line_id, order_id, product, region, amount) VALUES
    (1, 1, 'Rice', 'Cairo', 150.00),
    (2, 1, 'Oil', 'Cairo', 100.00),
    (3, 2, 'Tea', 'Cairo', 99.50),
    (4, 3, 'Rice', 'Tanta', 300.00),
    (5, 3, 'Oil', 'Tanta', 180.00),
    (6, 4, 'Tea', 'Alex', 75.00),
    (7, 5, 'Rice', 'Alex', 900.00),
    (8, 5, 'Oil', 'Alex', 350.00),
    (9, 6, 'Tea', 'Tanta', 60.00),
    (10, 7, 'Rice', NULL, 480.00),
    (11, 8, 'Oil', 'Cairo', 320.00),
    (12, 9, 'Tea', NULL, 99.50),
    (13, 10, 'Rice', 'Alex', 450.00),
    (14, 10, 'Oil', 'Cairo', 250.00),
    (15, 11, 'Tea', 'Alex', 45.00),
    (16, 12, 'Rice', 'Tanta', 300.00),
    (17, 12, 'Tea', 'Tanta', 210.00);
