| beat | starts at (s) | lines |
|---|---|---|
| P01_STOCK | 7.562 | termfocus ; wait:500 ; source ../../17/shop-db/pg.env ; psql -d star -c "SELECT sum(f.on_hand) FROM mart.fact_stock AS f JOIN mart.dim_product AS p ON p.product_key = f.product_key WHERE p.product = 'Rice'" ; psql -d star -c "SELECT sum(f.on_hand) FROM mart.fact_stock AS f JOIN mart.dim_product AS p ON p.product_key = f.product_key WHERE p.product = 'Rice' AND f.day = '2026-12-20'" |
