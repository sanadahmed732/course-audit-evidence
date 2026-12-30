# Lecture forty-seven: model answers

Keep these apart from the learner files. Each is one right answer, not the only one.

The checker copies the project to a new folder and puts its own rows there. In part one it builds fct_payments, brings a second night, builds again, and then builds once more with nothing new. In part two it takes a snapshot, changes the source, takes one more, and counts the rows of each product. It removes the folder at the end. It never changes the learner's files or warehouse.duckdb.

These answers look right, and the checker does not accept them:

- where paid_day > (select max(paid_day) from {{ this }}). A payment that arrives late is lost. This is the mistake of page p20.
- check_cols: ['cat']. A new price makes no new row. This is the mistake of page q18.
- incremental with no where. Each night reads all the old nights again.
- incremental with no unique_key. A payment that comes back is there twice.
- A table in place of incremental. The numbers are right, and each night builds all of it.
- A test that is missing on payment_id, or one that only warns.
- check_cols: all. loaded_at is new each time the file arrives, so each product gets a new row each time.
- strategy: timestamp with loaded_at. It has the same problem: loaded_at says when the row arrived, and not when it changed.

- check_cols that also has title. The task says that a new title alone makes no new row.
- A snapshot with no schema: history.
- prices_now with no where. The old prices come out too.
- prices_now that reads the source, and not products_history.
- Work that was not committed.

The checker accepts >= in place of > in the filter, because unique_key takes care of the rows that come again. It also accepts a filter that looks some days back.

Limits, to say plainly:

- dbt is pinned at dbt Core 1.12.8 with dbt-duckdb 1.12.0, as in lecture forty-six. The commands of this lecture were tested on 1.12.8 only.
- The install needs pypi.org and github.com both, as in lecture forty-six, and .venv takes about 350 MB. There is no file for Windows on ARM.
- The shop has some hundreds of orders, so the runs take the same time on the screen. The lecture shows the number of rows that were written, and not the seconds.
- With unique_key and no strategy, dbt-duckdb deletes the old rows and inserts the new ones. merge and append are there by name too, with incremental_strategy. Another adapter can have another list and another default.
- loaded_at is one time for a whole night here. When two files of one night can have the same loaded_at and come at two times, > loses the second one. Then >= is right, and it needs unique_key.
- fct_orders follows loaded_at of the order. A change in order_items alone, with no change in the order, is not seen before the next full refresh.

- A row that is deleted in the source stays in an incremental model until the next full refresh.
- A new column in the query is left out with no message. on_schema_change can change that, and it does not fill the old rows. The lecture teaches the full refresh only.
- The snapshot of the customers has the date of the change from the source. A snapshot with check has the time of the run, in UTC, so on the screen it is the day of the recording.
- fct_area_sales joins on the day of the order, so an order on the day of the move, before or after it, is counted in the old area. With the full time of the order it would be exact.
- An order of a customer that is not in customers_history is not in fct_area_sales. Here each customer was there before the first order.
- hard_deletes: invalidate closes the row with the time of the run, because the source does not say when the row was deleted. dbt says OK 0, because no new row came in.
- The nights have fixed dates in December 2026, so this lecture does not run dbt source freshness, and sources.yml has no hours. The tests of lecture forty-six are here only for fct_orders.
- The checker does not see who wrote the file. It runs what is there.

# In the lecture

Everything else in these files is made by start_grow.py.

- p09, In models/marts/fct_orders.sql, add a new line 2: `{{ config(materialized='incremental') }}`
- p11, In models/marts/fct_orders.sql, add a new line 18: `{% if is_incremental() %}`
- p11, In models/marts/fct_orders.sql, add a new line 19: `where orders.loaded_at > (select max(loaded_at) from {{ this }})`

- p11, In models/marts/fct_orders.sql, add a new line 20: `{% endif %}`
- p14, In models/marts/fct_orders.sql, change line 2 to: `{{ config(materialized='incremental', unique_key='order_id') }}`
- p17, In models/marts/fct_orders.sql, add a new line 15, four spaces in: `items.money / items.units as pounds_per_unit,`
- p20, In models/marts/fct_payments.sql, change line 6 to: `where loaded_at > (select max(loaded_at) from {{ this }})`
- q04, In snapshots/customers_history.yml, add a new line 7, six spaces in: `unique_key: id`
- q04, In snapshots/customers_history.yml, add a new line 8, six spaces in: `strategy: timestamp`
- q04, In snapshots/customers_history.yml, add a new line 9, six spaces in: `updated_at: changed_at`
- q10, In models/marts/fct_area_sales.sql, change line 9 to, four spaces in: `and orders.order_day >= customers.dbt_valid_from`
- q10, In models/marts/fct_area_sales.sql, add a new line 10, four spaces in: `and orders.order_day < coalesce(customers.dbt_valid_to, '9999-12-31')`
- q13, In snapshots/customers_history.yml, add a new line 10, six spaces in: `hard_deletes: invalidate`
- q18, In snapshots/products_history.yml, change line 9 to, six spaces in: `check_cols: ['list_price_piasters', 'cat']`

# Part one

models/marts/fct_payments.sql


```sql
-- One row for each payment. A night adds only what arrived after the last one.
{{ config(materialized='incremental', unique_key='payment_id') }}
select payment_id, order_id, method, amount, paid_day, loaded_at
from {{ ref('stg_payments') }}
{% if is_incremental() %}
where loaded_at > (select max(loaded_at) from {{ this }})
{% endif %}
```

models/marts/fct_payments.yml

```yaml
# What we promise about fct_payments.
models:
  - name: fct_payments

    description: One row for each payment, by the time at which it arrived.
    columns:
      - name: payment_id
        data_tests:
          - unique
          - not_null
```

# Part two

snapshots/products_history.yml

```yaml
# Each product, with its old prices too. The source has no column that says when a row changed.
snapshots:
  - name: products_history

    relation: source('raw', 'products')
    config:
      schema: history
      unique_key: id
      strategy: check
      check_cols: ['list_price_piasters', 'cat']
```

models/marts/prices_now.sql

```sql
-- One row for each product, with the price of today. The old prices stay in products_history.
select
    id as product_id,
    title as product_name,
    {{ to_pounds('list_price_piasters') }} as list_price

from {{ ref('products_history') }}
where dbt_valid_to is null
```
