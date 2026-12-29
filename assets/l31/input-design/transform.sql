-- The rules of map.csv, and nothing else. It reads work.new_orders, and it writes work.clean_orders.
DROP TABLE IF EXISTS work.clean_orders;
CREATE TABLE work.clean_orders AS
SELECT DISTINCT ON (o.order_id) o.order_id, (o.ordered_at AT TIME ZONE 'UTC' AT TIME ZONE 'Africa/Cairo')::date AS order_day, coalesce(b.name, 'Web') AS branch,
    CASE WHEN o.status IN ('canceled', 'Cancelled') THEN 'cancelled' ELSE o.status END AS status, o.items_amount
FROM work.new_orders AS o
LEFT JOIN :target.branches AS b ON b.branch_id = o.branch_id
WHERE o.channel <> 'test'
ORDER BY o.order_id, o.line_id DESC;
