WITH placed AS (
    SELECT
        customer_id,
        order_id,
        amount,
        rank() OVER (PARTITION BY customer_id ORDER BY amount DESC) AS place
    FROM sales.orders
)
SELECT c.name, p.order_id, p.amount, p.place
FROM placed AS p
JOIN sales.customers AS c ON c.customer_id = p.customer_id
WHERE p.place <= 2
ORDER BY c.customer_id, p.place, p.order_id;
