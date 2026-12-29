SELECT
    order_id,
    customer_id,
    amount,
    round(100 * amount / sum(amount) OVER (PARTITION BY customer_id), 1) AS share
FROM sales.orders
ORDER BY order_id;
