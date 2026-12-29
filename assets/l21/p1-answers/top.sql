WITH sold AS (
    SELECT COALESCE(region, 'unknown') AS region, product, sum(amount) AS total
    FROM sales.lines
    GROUP BY COALESCE(region, 'unknown'), product
),
placed AS (
    SELECT region, product, total,
        rank() OVER (PARTITION BY region ORDER BY total DESC) AS place
    FROM sold
)
SELECT region, product, total, place
FROM placed
WHERE place <= 2
ORDER BY region, place, product;
