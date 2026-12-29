WITH numbered AS (
    SELECT
        customer_id,
        order_id,
        ordered_on,
        row_number() OVER (
            PARTITION BY customer_id
            ORDER BY ordered_on DESC, order_id DESC
        ) AS newest
    FROM sales.orders
)
SELECT c.name, n.order_id, n.ordered_on
FROM numbered AS n
JOIN sales.customers AS c ON c.customer_id = n.customer_id
WHERE n.newest = 1
ORDER BY c.customer_id;
