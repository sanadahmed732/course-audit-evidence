# Design: the orders, from the app to the report
leave it empty
- source: shop.branches, shop.offers and shop.orders
- target: the same three names in report
- runs: every night at 23:45, after the data of 22:00
- extract: copies the new lines as they are
- transform: the rules of map.csv, and nothing else
- load: writes the rows, and counts them
- patterns: loads.csv says full or incremental for each table
- config: config.json, and the password stays in pg.env
