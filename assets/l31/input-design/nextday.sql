-- One day later: the app has written the lines of 19 December. psql -d design -f nextday.sql
\set QUIET on
BEGIN;
INSERT INTO shop.orders SELECT * FROM later.orders ON CONFLICT DO NOTHING;
COMMIT;
\echo 19 December is there now
