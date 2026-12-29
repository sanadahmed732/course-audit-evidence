BEGIN;
TRUNCATE raw.orders, raw.lines;
\copy raw.orders FROM 'lake/orders.csv' CSV HEADER
\copy raw.lines FROM 'lake/lines.csv' CSV HEADER
COMMIT;
