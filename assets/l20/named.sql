-- The same answer as inside.sql, and easier to read: the step that was between the brackets
-- is lifted to the top and given the name received with the word WITH. Below, only the name is written.
WITH received AS (
    SELECT order_id, sum(amount) AS received
    FROM sales.payments
    GROUP BY order_id
)
SELECT o.order_id, o.amount, received.received
FROM sales.orders AS o
JOIN received ON received.order_id = o.order_id
ORDER BY o.order_id;
