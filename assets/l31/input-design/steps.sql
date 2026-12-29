-- The same work in three steps, with a count after each one.
WITH extracted AS (
    SELECT * FROM shop.orders
), transformed AS (
    SELECT DISTINCT ON (order_id) * FROM extracted WHERE channel <> 'test' ORDER BY order_id, line_id DESC
), loaded AS (
    SELECT t.order_id, b.name FROM transformed AS t JOIN shop.branches AS b ON b.branch_id = t.branch_id
)
SELECT '1 extract' AS step, count(*) AS lines, count(DISTINCT order_id) AS orders FROM extracted
UNION ALL
SELECT '2 transform', count(*), count(DISTINCT order_id) FROM transformed
UNION ALL
SELECT '3 load', count(*), count(DISTINCT order_id) FROM loaded
ORDER BY step;
