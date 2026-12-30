# Lecture forty-eight: model answers

Keep these apart from the learner files. Each is one right answer, not the only one.

The checker copies the project to a new folder and puts trips of its own there: 23 that ended, one that did not, one that comes two times, one of a member who left, and some with two payments. In part one it runs dbt and compares the fact and the two dimensions. In part two it runs dbt build, brings one more load, runs it again, and then asks question four on trips where the weekend and the quiet days are known. After that it reads marts.yml, dictionary.md, decisions.md and README.md. It removes the folder at the end. It never changes the learner's files or warehouse.duckdb.

These answers look right, and the checker does not accept them:

- range that ends at date '2026-11-30'. The last day is lost. This is the mistake of page p19.
- dim_dates with the days of fct_trips only. The days with no trips are lost.
- is_weekend for Saturday and Sunday. The task says Friday and Saturday.
- A join in place of a left join in question four. The average forgets the days with no trips. This is the mistake of page q18.
- An average of the days that had trips. It is the same mistake with other words.
- fct_trips that joins the payments with no sum before. A trip with two payments is there two times.
- fct_trips with no member -1. The test of member_id stops dbt build.
- fct_trips that is a table, or incremental with no where. It reads the old loads again.
- A description of one or two words, or a dictionary.md that is older than marts.yml.
- Three decisions, or a decision with no Instead.
- README.md with a TODO in it.
- Work that was not committed.

Limits, to say plainly:

- The data is made up, and it is small. In this data the hours of the day and the length of a trip follow simple rules, so the answers are clean.
- dbt is pinned at dbt Core 1.12.8 with dbt-duckdb 1.12.0, as in lecture forty-seven. The install needs pypi.org and github.com both, and .venv takes about 350 MB. There is no file for Windows on ARM.
- A payment that arrives after its trip is not seen by the incremental fct_trips. Here a trip and its payments always arrive together. In a real app this has to be asked first.
- A trip that ends after its load is taken only when the app sends it again with a new loaded_at.
- A trip that comes back with another start time or another loaded_at is two rows in stg_trips, because distinct compares each column. Then the test of trip_id stops the build.
- dim_members keeps the plan of today, and writes over the old one. So question three is about the plan of today, and not about the plan on the day of the trip. A snapshot, as in lecture forty-seven, would change that.
- Sources are fresh for less than 24 hours after load 2. After that dbt source freshness warns, and after 48 hours night.sh stops before the build. load_raw.py 2 brings a new time.
- questions/ holds plain SQL that names the schema bikes. dbt does not build these files, so a new name of a mart has to be changed there too.
- The checker counts words in the descriptions and in the decisions. It does not know if a reason is good, so read them yourself.
- The checker does not look at GitHub. Open the link in a private window to see what others see.
- The checker does not see who wrote the file. It runs what is there.

# In the lecture

Everything else in these files is made by start_bikes.py.

- p08, In docs/erd.md, add a new line 33, four spaces in: `DIM_STATIONS ||--o{ FCT_TRIPS : "starts at"`
- p10, In models/staging/stg_trips.sql, add a new line 11: `where ended_at is not null`
- p13, In models/intermediate/int_trip_money.sql, add a new line 4, four spaces in: `sum(amount) as money`
- p13, In models/intermediate/int_trip_money.sql, add a new line 6: `group by trip_id`
- p14, In models/marts/fct_trips.sql, change line 12 to: `left join {{ ref('int_trip_money') }} as paid on paid.trip_id = trips.trip_id`
- p14, In models/marts/fct_trips.sql, change line 9 to, four spaces in: `paid.money,`
- p19, In models/marts/dim_dates.sql, change line 8 to, four spaces in: `date '2026-12-01',`
- q04, In models/marts/marts.yml, add a new line 13, sixteen spaces in: `to: ref('dim_members')`
- q04, In models/marts/marts.yml, add a new line 14, sixteen spaces in: `field: member_id`
- q05, In models/marts/fct_trips.sql, change line 4 to, four spaces in: `coalesce(members.member_id, -1) as member_id,`
- q05, In models/marts/fct_trips.sql, add a new line 13: `left join {{ ref('stg_members') }} as members on members.member_id = trips.member_id`
- q05, In models/marts/dim_members.sql, add a new line 4: `union all select -1, 'unknown', null`
- q07, In models/marts/fct_trips.sql, add a new line 2: `{{ config(materialized='incremental', unique_key='trip_id') }}`
- q08, In models/marts/fct_trips.sql, add a new line 15: `{% if is_incremental() %}`
- q08, In models/marts/fct_trips.sql, add a new line 16: `where trips.loaded_at > (select max(loaded_at) from {{ this }})`
- q08, In models/marts/fct_trips.sql, add a new line 17: `{% endif %}`
- q09, In models/staging/sources.yml, add a new line 7, eight spaces in: `warn_after: {count: 24, period: hour}`
- q09, In models/staging/sources.yml, add a new line 8, eight spaces in: `error_after: {count: 48, period: hour}`
- q11, In models/marts/marts.yml, add a new line 26, eight spaces in: `description: The hour on the clock when the trip started.`
- q11, In models/marts/marts.yml, add a new line 28, eight spaces in: `description: How long the trip was, in whole minutes.`
- q13, In docs/decisions.md, add a new line 10: `Why     : The ride happened, and somebody paid for it.`
- q18, In questions/4.sql, change line 6 to: `left join bikes.fct_trips as trips on trips.day = dates.day`

# Part one

models/marts/dim_stations.sql

```sql
-- One row for each station.
select station_id, station_name, area
from {{ ref('stg_stations') }}
```

models/marts/dim_dates.sql

```sql
-- One row for each day of November 2026, with trips or without.
select
    cast(day as date) as day,
    dayname(day) as weekday,
    dayofweek(day) in (5, 6) as is_weekend
from range(
    date '2026-11-01',
    date '2026-12-01',
    interval 1 day
) as days(day)
```

# Part two

questions/4.sql

```sql
-- Is the weekend busier than the other days?
select
    dates.is_weekend,
    round(count(trips.trip_id) / count(distinct dates.day), 1) as trips_per_day
from bikes.dim_dates as dates
left join bikes.fct_trips as trips on trips.day = dates.day
group by dates.is_weekend
order by dates.is_weekend
```

models/marts/marts.yml

```yaml
# What we promise about the marts, and what their columns mean.
models:
  - name: fct_trips
    description: One row for each trip that ended.
    columns:
      - name: trip_id
        description: The number of the trip in the app.
        data_tests: [unique, not_null]
      - name: member_id
        description: The member who took the bike, or -1.
        data_tests:
          - relationships:
              arguments:
                to: ref('dim_members')
                field: member_id
      - name: station_id
        description: The station where the trip started.
        data_tests:
          - relationships:
              arguments: {to: ref('dim_stations'), field: station_id}
      - name: day
        description: The day on which the trip started.
        data_tests:
          - relationships:
              arguments: {to: ref('dim_dates'), field: day}
      - name: start_hour
        description: The hour on the clock when the trip started.
      - name: minutes
        description: How long the trip was, in whole minutes.
      - name: money
        description: Pounds paid for the trip, all payments together.
      - name: loaded_at
        description: When the trip arrived here, in UTC.
  - name: dim_members
    description: One row for each member, and one more for the members who are not known.
    columns:
      - name: member_id
        description: The number of the member, or -1.
        data_tests: [unique, not_null]
      - name: plan
        description: How the member pays today.
        data_tests:
          - accepted_values:
              arguments: {values: ['monthly', 'pay as you go', 'unknown']}
      - name: joined_on
        description: The day of joining, empty for -1.
  - name: dim_stations
    description: One row for each station.
    columns:
      - name: station_id
        description: The number of the station in the app.
        data_tests: [unique, not_null]
      - name: station_name
        description: The name, with one spelling.
      - name: area
        description: The part of the city.
  - name: dim_dates
    description: One row for each day of November 2026, with trips or without.
    columns:
      - name: day
        description: One day of November 2026.
        data_tests: [unique, not_null]
      - name: weekday
        description: The name of the day, like Friday.
      - name: is_weekend
        description: True on Friday and on Saturday.
```

docs/decisions.md

```md
# Decisions

## The grain
What    : One row of fct_trips is one trip that ended.
Why     : Each question asks about trips, and a trip with no end has no minutes and no money yet.
Instead : One row for each payment. Then a trip with two payments is counted two times.

## The trips of a member who left
What    : They go to the member -1, whose plan is unknown.
Why     : The ride happened, and somebody paid for it.
Instead : Leave them out. Then the money is not the money of the source.

## fct_trips is incremental, and the dimensions are not
What    : A load adds its own trips to fct_trips. dbt builds the dimensions again each time.
Why     : Trips grow every day. Stations and members are some tens of rows, and they take no time.
Instead : Build everything again each night. It is simpler, and it is right as long as the data is small.

## A day with no trips is in dim_dates
What    : dim_dates has all the 30 days, and it does not read fct_trips.
Why     : 13 November had no trips. An average that forgets it makes the weekend look busier.
Instead : Take the days from fct_trips. Then a quiet day is never seen.
```

README.md, the answers

```text
1. Which station brings the most money? Corniche, with 10275.50 pounds from 470 trips.
2. At which hour do people take the most bikes? 17, with 327 trips. 18 comes next.
3. Do monthly members ride longer? No. A trip is 21.8 minutes for them, and 44.1 for the others.
4. Is the weekend busier than the other days? No. It has 48.8 trips a day, and the other days have 52.3.
```
