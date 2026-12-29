-- What we have to know about a table before we choose how to load it.
-- last_day: the lines written in the last day of the data. gone: what was there last night, and is not there now.
SELECT 'branches' AS source_table, (SELECT count(*) FROM shop.branches) AS lines, NULL::bigint AS last_day, 0 AS gone, '(none)' AS date_columns
UNION ALL
SELECT 'offers', (SELECT count(*) FROM shop.offers), NULL, (SELECT count(*) FROM yesterday.offers AS y WHERE NOT EXISTS (SELECT 1 FROM shop.offers AS o WHERE o.offer_id = y.id)), '(none)'
UNION ALL
SELECT 'orders', count(*), count(*) FILTER (WHERE written_at > '2026-12-17 22:00'), 0, 'ordered_at and written_at' FROM shop.orders;
