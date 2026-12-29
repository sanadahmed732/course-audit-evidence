-- One row for each order, and next to it all the payments of that order together.
-- The brackets hold a small answer of their own: one row for each order, with its payments added up.
-- It is given the letter r, and the orders are joined to it.
SELECT o.order_id, o.amount, r.received
FROM sales.orders AS o
JOIN (
    SELECT order_id, sum(amount) AS received
    FROM sales.payments
    GROUP BY order_id
) AS r ON r.order_id = o.order_id
ORDER BY o.order_id;
