-- One night, 18 December. Last night we stopped at 2026-12-17 22:00. What is new since then, by each of the two columns?
SELECT count(*) FILTER (WHERE written_at > '2026-12-17 22:00') AS by_written_at,
    count(*) FILTER (WHERE ordered_at AT TIME ZONE 'UTC' AT TIME ZONE 'Africa/Cairo' > '2026-12-17 22:00') AS by_ordered_at
FROM shop.orders;
