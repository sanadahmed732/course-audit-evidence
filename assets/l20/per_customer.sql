SELECT
    c.customer_id,
    c.name,
    count(*) AS orders,
    sum(o.amount) AS total
FROM sales.customers AS c
LEFT JOIN sales.orders AS o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.name
ORDER BY c.customer_id;
