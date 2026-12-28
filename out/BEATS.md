| beat | starts at (s) | lines |
|---|---|---|
| C03_MAKE_PROJECT | 7.604 | termfocus ; cd /c/course @2500 ; mkdir 18 @2500 ; cd 18 @2500 ; cp ../start_queries.py ../check_queries.py . @2500 ; ls @3000 ; python start_queries.py @3500 ; cd shop-queries @2500 ; source ../../17/shop-db/pg.env @2500 ; psql -c "SELECT current_database()" @3500 |
| C04_MORE_ROWS | 114.969 | termfocus ; psql -f fill.sql @4000 ; psql -c "SELECT * FROM sales.customers" @5000 ; psql -c "SELECT * FROM sales.orders" @5500 |
