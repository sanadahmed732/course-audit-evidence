SELECT
    line_id,
    product,
    amount,
    row_number() OVER (PARTITION BY product ORDER BY amount DESC, line_id) AS number,
    rank() OVER (PARTITION BY product ORDER BY amount DESC) AS place,
    dense_rank() OVER (PARTITION BY product ORDER BY amount DESC) AS step
FROM sales.lines
ORDER BY product, number;
