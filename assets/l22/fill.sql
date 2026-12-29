-- Empties the two tables of lecture seventeen, and fills them again with more rows.
-- The tables themselves do not change. You can run this file as often as you like.
DELETE FROM sales.orders;
DELETE FROM sales.customers;
INSERT INTO sales.customers (customer_id, name, card, joined_on) VALUES
    (1, 'Mona', '00017', '2026-11-02'),
    (2, 'Karim', '00023', '2026-11-15'),
    (3, 'Salma', NULL, '2026-12-01'),
    (4, 'Omar', '00031', '2026-12-03'),
    (5, 'nour', '00042', '2026-12-04'),
    (6, 'Hany ', NULL, '2026-12-06'),
    (7, 'Laila', '00058', '2026-12-10'),
    (8, 'Omar', '00064', '2026-12-14');
INSERT INTO sales.orders (order_id, customer_id, ordered_on, amount, paid) VALUES
    (1, 1, '2026-12-01', 250.00, true),
    (2, 1, '2026-12-05', 99.50, false),
    (3, 2, '2026-12-07', 480.00, false),
    (4, 3, '2026-12-09', 75.00, true),
    (5, 4, '2026-12-09', 1250.00, true),
    (6, 2, '2026-12-11', 60.00, false),
    (7, 7, '2026-12-12', 480.00, true),
    (8, 1, '2026-12-14', 320.00, false),
    (9, 5, '2026-12-15', 99.50, true),
    (10, 4, '2026-12-16', 700.00, false),
    (11, 3, '2026-12-18', 45.00, true),
    (12, 2, '2026-11-28', 510.00, true);
