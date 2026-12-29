| beat | starts at (s) | lines |
|---|---|---|
| P01_ENV_L | 8.063 | termfocus ; source ../../17/shop-db/pg.env @700 |
| P01_ENV_R | 32.551 | termfocus ; source ../../17/shop-db/pg.env @700 |
| P01_RUN_DIES | 57.27 | termfocus ; psql -f dies.sql @7000 |
| P01_KILL | 93.449 | termfocus ; psql -f kill.sql @4500 |
| P01_WAIT | 118.983 | termfocus |
| P01_ASK | 120.923 | termfocus ; psql -c "SELECT order_id, paid, (SELECT count(*) FROM sales.payments AS p WHERE p.order_id = o.order_id) AS payments FROM sales.orders AS o WHERE order_id = 8" @4500 |
