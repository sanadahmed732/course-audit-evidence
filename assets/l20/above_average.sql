-- The step totals holds the total of every customer. It is used twice: once for the rows,
-- and once for the average that the rows are compared with.
-- If the sum is written twice and only one of them is corrected, the report lies to you.
WITH totals AS (
    SELECT customer_id, sum(amount) AS total
    FROM sales.orders
    GROUP BY customer_id
)
SELECT c.name, t.total, round((SELECT avg(total) FROM totals), 2) AS average
FROM totals AS t
JOIN sales.customers AS c ON c.customer_id = t.customer_id
WHERE t.total > (SELECT avg(total) FROM totals)
ORDER BY t.total DESC;
