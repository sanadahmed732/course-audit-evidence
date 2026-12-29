WITH beside AS (
    SELECT order_id, customer_id, amount, avg(amount) OVER (PARTITION BY customer_id) AS average
    FROM sales.orders
)
SELECT b.order_id, c.name, b.amount, round(b.average, 2) AS average
FROM beside AS b
JOIN sales.customers AS c ON c.customer_id = b.customer_id
WHERE b.amount > b.average
ORDER BY b.order_id;
