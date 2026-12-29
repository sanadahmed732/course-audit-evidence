SELECT
    order_id,
    amount,
    row_number() OVER (ORDER BY amount DESC, order_id) AS number,
    rank() OVER (ORDER BY amount DESC) AS place,
    dense_rank() OVER (ORDER BY amount DESC) AS step
FROM sales.orders
ORDER BY number;
