-- The payments, as the bank sent them. You can run this file as often as you like.
-- order_id has no foreign key, on purpose: the bank may send a number that is not ours, or no number.
DROP TABLE IF EXISTS sales.payments;
CREATE TABLE sales.payments (
    payment_id integer PRIMARY KEY,
    order_id integer,
    paid_on date NOT NULL,
    amount numeric(10,2) NOT NULL CHECK (amount > 0)
);
INSERT INTO sales.payments (payment_id, order_id, paid_on, amount) VALUES
    (1, 12, '2026-11-29', 510.00),
    (2, 1, '2026-12-02', 250.00),
    (3, 4, '2026-12-09', 75.00),
    (4, 5, '2026-12-10', 625.00),
    (5, 5, '2026-12-10', 625.00),
    (6, 7, '2026-12-13', 480.00),
    (7, 9, '2026-12-15', 99.50),
    (8, 99, '2026-12-16', 60.00),
    (9, NULL, '2026-12-17', 320.00),
    (10, 10, '2026-12-17', 300.00);
