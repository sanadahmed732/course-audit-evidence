BEGIN;
DROP TABLE IF EXISTS mart.months;
CREATE TABLE mart.months AS
SELECT to_char(ordered_on, 'YYYY-MM') AS month, count(*) AS orders, sum(amount) AS total
FROM raw.orders
GROUP BY to_char(ordered_on, 'YYYY-MM');
COMMIT;
