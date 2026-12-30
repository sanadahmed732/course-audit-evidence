# Lecture forty-six: model answers

Keep these apart from the learner files. Each is one right answer, not the only one.

The checker copies the project to a new folder and puts its own rows there. In part one it runs the learner's tests twice: once on good rows, where all of them have to pass, and once on rows where each promise is broken, where each of them has to fail. In part two it reads the descriptions, and then it makes the raw tables older, hour by hour, and compares what dbt source freshness says. It removes the folder at the end. It never changes the learner's files or warehouse.duckdb.

These answers look right, and the checker does not accept them:

- where amount < 0. The payment of zero pounds passes. This is the mistake of page p20.
- period: day in place of period: hour. The table can be 24 days old before anything stops. This is the mistake of page q19.
- A test on another column, or a test that is missing. A run where every test passes says nothing about a promise that nobody wrote.
- severity: warn on a promise of the payments. The task asks each of them to stop the work.
- accepted_values with a method missing. It fails on good rows.
- payment_above_zero.sql that gives back the good payments. A test looks for the wrong rows.
- A description that only repeats the name of the column, or has fewer than four words.
- money with no unit.
- New hours for all the tables, when only order_items needs them.
- products asked about each night again.
- Work that was not committed.

Limits, to say plainly:

- dbt is pinned at dbt Core 1.12.8 with dbt-duckdb 1.12.0, as in lecture forty-five. The commands of this lecture were tested on 1.12.8 only. The word arguments: under a test is for dbt 1.10.5 and newer.
- The install needs pypi.org and github.com both, as in lecture forty-five, and .venv takes about 350 MB. There is no file for Windows on ARM.
- select distinct is right here because the two lines of order 1043 are the same in each column. If the same order comes twice with two statuses, distinct keeps both, and the test fails again. Then the newest line has to be chosen, with row_number.
- The hours are counted from the moment load_raw.py runs. In a company nobody writes loaded_at by hand: the ingestion does it.
- sales_equal_payments looks at two finished tables, so it runs after both of them are built. It cannot keep a wrong number out of fct_daily_sales. It says that the number is wrong, and the night does not end with The report is ready.
- loaded_at has to be in UTC. dbt reads a time with no zone as UTC.
- payments with a new loaded_at and old rows pass the freshness. Freshness asks when something arrived, and not what is in it.
- threads is 1 in profiles.yml, so the order on the screen is the same each time.
- dbt docs serve opens a page in the browser. The filming harness has no browser, so page q06 only names the command, and the lecture shows the same words in the terminal with show.py.
- The checker counts the words of a description and looks for a unit. It does not understand a sentence, so read the sentences yourself.

- The checker does not see who wrote the file. It runs what is there.

# In the lecture

Everything else in these files is made by start_trust.py.

- p09, In models/staging/stg_orders.yml, add a new line 6, eight spaces in: `data_tests:`
- p09, In models/staging/stg_orders.yml, add a new line 7, ten spaces in: `- unique`
- p09, In models/staging/stg_orders.yml, add a new line 8, ten spaces in: `- not_null`
- p12, In models/staging/stg_orders.sql, change line 2 to: `select distinct`
- p14, In models/staging/stg_orders.sql, change line 2 to: `select`
- p14, In models/staging/stg_orders.sql, change line 2 to: `select distinct`
- p15, In models/staging/stg_order_items.yml, add a new line 9, sixteen spaces in: `to: ref('stg_orders')`
- p15, In models/staging/stg_order_items.yml, add a new line 10, sixteen spaces in: `field: order_id`
- p17, In models/staging/stg_order_items.yml, add a new line 11, fourteen spaces in: `config:`
- p17, In models/staging/stg_order_items.yml, add a new line 12, sixteen spaces in: `severity: warn`
- p18, In tests/sales_equal_payments.sql, add a new line 8: `where sales.money is distinct from payments.total_money`
- p20, In tests/payment_above_zero.sql, change line 4 to: `where amount <= 0`
- q05, In models/marts/fct_daily_sales.yml, add a new line 4, four spaces in: `description: One row for each day. Cancelled orders are not here.`
- q05, In models/marts/fct_daily_sales.yml, add a new line 7, eight spaces in: `description: The day of the order, and not the day of the payment.`
- q07, In models/marts/fct_daily_sales.yml, add a new line 13, eight spaces in: `description: "{{ doc('pounds') }}"`
- q07, In models/marts/fct_daily_payments.yml, add a new line 9, eight spaces in: `description: "{{ doc('pounds') }}"`
- q08, In dbt_project.yml, add a new line 18, six spaces in: `+persist_docs:`
- q08, In dbt_project.yml, add a new line 19, eight spaces in: `relation: true`
- q08, In dbt_project.yml, add a new line 20, eight spaces in: `columns: true`
- q12, In models/staging/sources.yml, add a new line 7, eight spaces in: `warn_after: {count: 12, period: hour}`
- q12, In models/staging/sources.yml, add a new line 8, eight spaces in: `error_after: {count: 36, period: hour}`
- q14, In models/staging/sources.yml, add a new line 14, eight spaces in: `config:`
- q14, In models/staging/sources.yml, add a new line 15, ten spaces in: `freshness: null`
- q19, In models/staging/sources.yml, change line 15 to, twelve spaces in: `error_after: {count: 24, period: hour}`

# Part one


models/staging/stg_payments.yml

```yaml
# What we promise about stg_payments.
models:
  - name: stg_payments
    columns:
      - name: payment_id
        data_tests:
          - unique
          - not_null
      - name: order_id
        data_tests:
          - relationships:
              arguments:
                to: ref('stg_orders')
                field: order_id
      - name: method
        data_tests:
          - accepted_values:
              arguments:
                values: ['cash', 'card', 'wallet']
```

tests/payment_above_zero.sql

```sql
-- Each payment that has no money in it.
select payment_id, amount
from {{ ref('stg_payments') }}
where amount <= 0

```

# Part two

models/marts/fct_product_sales.yml

```yaml
# What the columns of fct_product_sales mean.
models:
  - name: fct_product_sales
    description: One row for each product of the shop. A product that nobody bought is here too, with zeros.
    columns:
      - name: product_id
        description: The number of the product in the app.
      - name: product_name
        description: The name that the customer sees.
      - name: category
        description: Small letters, with one spelling for each category.
      - name: units
        description: Pieces sold. Cancelled orders are not counted.
      - name: money
        description: "{{ doc('pounds') }}"
```

models/staging/sources.yml

```yaml
# The tables that somebody else fills. dbt reads them, and never builds them.
sources:
  - name: raw
    config:
      loaded_at_field: loaded_at

      freshness:
        warn_after: {count: 12, period: hour}
        error_after: {count: 36, period: hour}
    tables:
      - name: orders
      - name: order_items
        config:
          freshness:
            warn_after: {count: 6, period: hour}
            error_after: {count: 24, period: hour}
      - name: payments
      - name: products
        config:
          freshness: null
```
