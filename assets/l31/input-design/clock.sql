-- The night of 17 December. The pipeline ran at 23:45, and the data that it saw stopped at 22:00.
-- What does the next night bring, if we write down 22:00, and if we write down 23:45?
SELECT count(*) FILTER (WHERE written_at > '2026-12-17 22:00') AS after_the_data,
    count(*) FILTER (WHERE written_at > '2026-12-17 23:45') AS after_the_clock,
    count(*) FILTER (WHERE written_at > '2026-12-17 22:00' AND written_at <= '2026-12-17 23:45') AS lost
FROM shop.orders;
