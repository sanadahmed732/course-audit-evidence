SELECT product, sum(amount) AS total
FROM raw.lines
GROUP BY product
ORDER BY product;
