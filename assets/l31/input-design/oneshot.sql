-- Everything in one query. How many orders did it bring?
SELECT count(*) AS orders
FROM (SELECT DISTINCT ON (order_id) * FROM shop.orders WHERE channel <> 'test' ORDER BY order_id, line_id DESC) AS o
JOIN shop.branches AS b ON b.branch_id = o.branch_id;
