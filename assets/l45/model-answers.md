# Lecture forty-five: model answers

Keep these apart from the learner files. Each is one right answer, not the only one.

The checker copies the project to a new folder, puts its own rows there (five products, five orders), runs dbt in that copy, and removes the folder at the end. It never changes the learner's files or warehouse.duckdb.

These answers look right, and the checker does not accept them:

- from raw.products, a typed table name. The numbers are right, and dbt does not know where they came from. This is the mistake of page p20.
- from shop.stg_products, for the same reason. It works on this computer, and fails on a new one. This is page p16.
- lower() without trim(), or trim() without lower(). The same category is counted twice.
- The price in piasters, or with no decimals.
- join in place of left join. Broom and Lamp fall out. This is the mistake of page q19.
- left join without coalesce. The products are there, with empty cells in place of 0.
- Counting cancelled orders.
- A mart that reads a source. The cleaning of the staging layer is lost.
- A mart that is built as a view, when the task asks for a table.
- Work that was not committed.

Limits, to say plainly:

- dbt is pinned at dbt Core 1.12.8 with dbt-duckdb 1.12.0. In late 2026 a new install of dbt with no number may bring version 2, which is another engine with other messages. The commands of this lecture were tested on 1.12.8 only.
- The install needs pypi.org and github.com both: one library that dbt Core brings, dbt-core-experimental-parser, downloads its Windows file (64 MB) from GitHub while pip works. It has a file for 64-bit Intel and AMD Windows, and none for Windows on ARM. The folder .venv takes about 350 MB.
- threads is 1 in profiles.yml, so the order on the screen is the same each time. In a company it is higher, and models that do not need each other run together.
- dbt does not remove a table when its file is deleted. fresh.py empties the shop schema for this lecture. In a company this is done with care, by a person who knows who reads the table.
- fresh.py deletes only what dbt built. The raw tables stay.
- DuckDB is one file, and one program writes to it at a time. If another program holds warehouse.duckdb open, dbt stops.
- profiles.yml is inside the project and in Git, because it has no password. With a password it must stay out of Git.
- An ephemeral model can not be opened alone. dbt puts its text inside the model that reads it.
- Tests, docs, freshness, incremental models and snapshots are in lectures forty-six and forty-seven.
- The checker does not see who wrote the file. It runs what is there.

# In the lecture

Everything else in these files is made by start_dbt.py.

- p10, In models/staging/stg_orders.sql, add a new line 5, four spaces in: `lower(trim(status)) as status,`
- p12, In models/staging/stg_orders.sql, change line 7 to: `from {{ source('raw', 'orders') }}`
- p17, In models/daily_orders.sql, change line 5 to: `from {{ ref('stg_orders') }}`
- p20, In models/staging/stg_products.sql, change line 7 to: `from {{ source('raw', 'products') }}`
- q05, In models/intermediate/int_order_totals.sql, add a new line 3, four spaces in: `select * from {{ ref('stg_orders') }}`
- q05, In models/intermediate/int_order_totals.sql, add a new line 6, four spaces in: `select * from {{ ref('stg_order_items') }}`
- q08, In dbt_project.yml, add a new line 16, four spaces in: `marts:`
- q08, In dbt_project.yml, add a new line 17, six spaces in: `+materialized: table`
- q09, In models/intermediate/int_order_totals.sql, add a new line 1: `{{ config(materialized='ephemeral') }}`
- q12, In models/marts/fct_daily_payments.sql, add a new line 1: `{% set methods = ['cash', 'card', 'wallet'] %}`
- q12, In models/marts/fct_daily_payments.sql, add a new line 5, four spaces in: `{% for method in methods %}`
- q12, In models/marts/fct_daily_payments.sql, add a new line 7, four spaces in: `{% endfor %}`
- q14, In models/staging/stg_order_items.sql, change line 6 to, four spaces in: `{{ to_pounds('unit_price_piasters') }} as unit_price`
- q16, In models/intermediate/int_order_totals.sql, change line 4 to, four spaces in: `select * from {{ ref('stg_order') }}`
- q16, In models/intermediate/int_order_totals.sql, change line 4 to, four spaces in: `select * from {{ ref('stg_orders') }}`
- q19, In models/marts/fct_product_sales.sql, change line 19 to: `left join sold on sold.product_id = products.product_id`

# Part one

models/staging/stg_products.sql

```sql
-- One row for each product. The category has one spelling, and the price is in pounds.
select
    id as product_id,
    title as product_name,
    lower(trim(cat)) as category,
    cast(list_price_piasters / 100.0 as decimal(12, 2)) as list_price
from {{ source('raw', 'products') }}
```

models/category_products.sql (page q03 moves it to models/marts)

```sql
-- One row for each category, with the number of its products.
select
    category,
    count(*) as products
from {{ ref('stg_products') }}
group by category
```

# Part two

models/marts/fct_product_sales.sql

```sql
-- One row for each product of the shop, with what it sold. Cancelled orders do not count.
with sold as (
    select
        items.product_id,
        sum(items.quantity) as units,
        sum(items.quantity * items.unit_price) as money
    from {{ ref('stg_order_items') }} as items
    join {{ ref('stg_orders') }} as orders on orders.order_id = items.order_id
    where orders.status <> 'cancelled'
    group by items.product_id
)
select
    products.product_id,
    products.product_name,
    products.category,
    coalesce(sold.units, 0) as units,
    coalesce(sold.money, 0) as money
from {{ ref('stg_products') }} as products
left join sold on sold.product_id = products.product_id
```

