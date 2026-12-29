-- Is the target the same as if we had loaded everything again? We build it from all the lines, and we compare both ways.
WITH truth AS (
    SELECT DISTINCT ON (o.order_id) o.order_id, (o.ordered_at AT TIME ZONE 'UTC' AT TIME ZONE 'Africa/Cairo')::date AS order_day, coalesce(b.name, 'Web') AS branch,
        CASE WHEN o.status IN ('canceled', 'Cancelled') THEN 'cancelled' ELSE o.status END AS status, o.items_amount
    FROM shop.orders AS o
    LEFT JOIN shop.branches AS b ON b.branch_id = o.branch_id
    WHERE o.channel <> 'test'
    ORDER BY o.order_id, o.line_id DESC
)
SELECT (SELECT count(*) FROM truth) AS from_all_lines, (SELECT count(*) FROM report.orders) AS in_the_target,
    (SELECT count(*) FROM (SELECT * FROM truth EXCEPT SELECT * FROM report.orders) AS a) + (SELECT count(*) FROM (SELECT * FROM report.orders EXCEPT SELECT * FROM truth) AS b) AS different;
