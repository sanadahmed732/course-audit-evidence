-- The same facts for the 5 tables of the task.
SELECT 'reasons' AS source_table, (SELECT count(*) FROM shop.reasons) AS lines, NULL::bigint AS last_day, 0 AS gone, '(none)' AS date_columns
UNION ALL
SELECT 'drivers', count(*), count(*) FILTER (WHERE changed_at > '2026-12-17 21:00'), (SELECT count(*) FROM yesterday.drivers AS y WHERE NOT EXISTS (SELECT 1 FROM shop.drivers AS d WHERE d.driver_id = y.id)), 'changed_at' FROM shop.drivers
UNION ALL
SELECT 'stock', (SELECT count(*) FROM shop.stock), NULL, 0, '(none)'
UNION ALL
SELECT 'refunds', count(*), count(*) FILTER (WHERE written_at > '2026-12-17 21:00'), 0, 'refunded_at and written_at' FROM shop.refunds
UNION ALL
SELECT 'visits', count(*), count(*) FILTER (WHERE visited_at > '2026-12-17 21:00'), 0, 'visited_at' FROM shop.visits;
