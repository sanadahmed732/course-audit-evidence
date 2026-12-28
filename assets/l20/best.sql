SELECT
    c.name,
    count(*) AS orders,
    sum(o.amount) AS total
FROM sales.customers AS c
JOIN sales.orders AS o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.name
HAVING sum(o.amount) > 500
ORDER BY total DESC;
