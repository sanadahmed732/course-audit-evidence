# Makes the folder of lecture forty-eight: the data of a small bike company, a dbt project that is half built, and the task.
# It reads no folder of an earlier lecture, and it changes none. The company and all its data are made up (seed 2027).
# There is no password here: DuckDB is a file on your own disk. Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE / "bike-warehouse"

NEEDS = """dbt-core==1.12.8
dbt-duckdb==1.12.0
duckdb==2.0.1
"""

IGNORE = """.venv/
target/

logs/
dbt_packages/
*.duckdb
__pycache__/
.user.yml
"""

PROJECT_YML = """# The dbt project of the bikes. dbt reads this file first.
name: bike_warehouse
version: "1.0"
profile: bikes
model-paths: ["models"]
macro-paths: ["macros"]

flags:
  send_anonymous_usage_stats: false

  use_colors: false

models:
  bike_warehouse:
    staging:
      +materialized: view
    intermediate:
      +materialized: view
    marts:
      +materialized: table
"""

PROFILES = """# How dbt reaches the warehouse. A real server would need a password here, and then this file stays out of Git.
bikes:
  target: dev
  outputs:

    dev:
      type: duckdb
      path: warehouse.duckdb
      schema: bikes
      threads: 1
"""

LOAD = '''# Fills the raw tables: python load_raw.py 1, and later python load_raw.py 2
# In a company the ingestion does this. Load 1 has the trips of 1 to 29 November. Load 2 has the trips of 30 November.
# Load 2 can come again. It has the same trips, with a new loaded_at. loaded_at is in UTC, and it is counted from now.
import random
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import duckdb


STATIONS = [(1, " corniche", "River"), (2, "Station Square", "Center"), (3, "UNIVERSITY", "Campus"), (4, "Old Market ", "Center"), (5, "Stadium", "Campus"), (6, "River Garden", "River")]
# On Friday 13 November it rained all day, and nobody took a bike. The other Fridays and Saturdays are a little busier than the rest.
DAYS = [day for day in range(1, 30) if day != 13 for _ in range(8 if datetime(2026, 11, day).weekday() in (4, 5) else 7)]


def trips_of(days, first, many, seed):
    numbers = random.Random(seed)
    trips, payments = [], []
    for number in range(first, first + many):
        start = datetime(2026, 11, numbers.choice(days), numbers.choice([7, 8, 8, 9, 12, 15, 16, 17, 17, 17, 18, 18, 19, 20]), numbers.randrange(60))
        monthly = numbers.randrange(2)
        member = 2 * numbers.randrange(1, 41) - monthly
        minutes = numbers.randrange(5, 40) if monthly else numbers.randrange(15, 75)
        end = start + timedelta(minutes=minutes)
        trips.append([number, member, numbers.choice([1, 1, 1, 2, 2, 3, 3, 4, 5, 6]), start, end])

        price = 500 + 50 * minutes
        wallet = 500 if numbers.randrange(5) == 0 else 0
        payments += [(number, "wallet", wallet)] if wallet else []
        payments.append((number, "cash", price - wallet))
    return trips, payments


load = sys.argv[1] if len(sys.argv) == 2 else ""
if load not in ("1", "2"):
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if load == "2" and not Path("warehouse.duckdb").is_file():
    print("STOPPED: load 1 comes first.")
    sys.exit(1)
now = datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)
with duckdb.connect("warehouse.duckdb") as bikes:

    here = bikes.execute("SELECT count(*) FROM duckdb_tables() WHERE schema_name = 'raw'").fetchone()[0]
    if load == "2" and not here:
        print("STOPPED: load 1 comes first.")
        sys.exit(1)
    if load == "1":
        bikes.execute("CREATE SCHEMA IF NOT EXISTS raw")
        bikes.execute("CREATE OR REPLACE TABLE raw.stations (id INTEGER, name VARCHAR, area VARCHAR)")
        bikes.execute("CREATE OR REPLACE TABLE raw.members (id INTEGER, plan VARCHAR, joined_on DATE)")
        bikes.execute("CREATE OR REPLACE TABLE raw.trips (id INTEGER, member_id INTEGER, station_id INTEGER, started_at TIMESTAMP, ended_at TIMESTAMP, loaded_at TIMESTAMP)")
        bikes.execute("CREATE OR REPLACE TABLE raw.payments (trip_id INTEGER, method VARCHAR, amount_piasters INTEGER, loaded_at TIMESTAMP)")
        bikes.executemany("INSERT INTO raw.stations VALUES (?, ?, ?)", STATIONS)
        bikes.executemany("INSERT INTO raw.members VALUES (?, ?, ?)", [(number, "monthly" if number % 2 else "pay as you go", datetime(2026, 1 + number % 10, 1)) for number in range(1, 81)])
        trips, payments = trips_of(DAYS, 1, 1500, 2027)
        stamp = now - timedelta(hours=30)
        # Three things are wrong on purpose: 12 bikes are not back yet, one trip comes two times, and 7 trips are of a member who left.
        for place in range(12):

            trips[1400 + 7 * place][4] = None
        open_trips = {trip[0] for trip in trips if trip[4] is None}
        payments = [payment for payment in payments if payment[0] not in open_trips]
        for place in range(7):
            trips[100 + 150 * place][1] = 99
        trips.append(trips[650])
    else:
        trips, payments = trips_of([30], 1501, 52, 2028)
        stamp = now - timedelta(hours=2)
        bikes.execute("DELETE FROM raw.trips WHERE id > 1500")
        bikes.execute("DELETE FROM raw.payments WHERE trip_id > 1500")
    bikes.executemany("INSERT INTO raw.trips VALUES (?, ?, ?, ?, ?, ?)", [(*trip, stamp) for trip in trips])
    bikes.executemany("INSERT INTO raw.payments VALUES (?, ?, ?, ?)", [(*payment, stamp) for payment in payments])
print(f"Load {load}: {len(trips)} trips, {len(payments)} payments")
'''


LOOK = '''# Looks in the warehouse, and changes nothing:
#   python look.py raw     the raw tables, and what is strange in them
#   python look.py stg     the rows of stg_trips
#   python look.py fct     the rows and the money of fct_trips, next to the source
import sys
from pathlib import Path

import duckdb

what = sys.argv[1] if len(sys.argv) == 2 else ""
RAW = [
    ("stations", "SELECT count(*) FROM raw.stations"),
    ("members", "SELECT count(*) FROM raw.members"),
    ("trips", "SELECT count(*) FROM raw.trips"),
    ("payments", "SELECT count(*) FROM raw.payments"),
    ("trips that come two times", "SELECT count(*) - count(DISTINCT id) FROM raw.trips"),

    ("trips with no end", "SELECT count(*) FROM raw.trips WHERE ended_at IS NULL"),
    ("trips with two payments", "SELECT count(*) FROM (SELECT trip_id FROM raw.payments GROUP BY trip_id HAVING count(*) > 1)"),
    ("trips of a member not here", "SELECT count(*) FROM raw.trips WHERE member_id NOT IN (SELECT id FROM raw.members)"),
]
if not Path("warehouse.duckdb").is_file():
    print("STOPPED: there is no warehouse here yet. Type python load_raw.py 1 first.")
    sys.exit(1)
with duckdb.connect("warehouse.duckdb", read_only=True) as bikes:
    one = lambda question: bikes.execute(question).fetchone()
    if what == "raw":
        for name, question in RAW:
            print(f"{name:<27}: {one(question)[0]}")
    elif what == "stg":
        rows, trips = one("SELECT count(*), count(DISTINCT trip_id) FROM bikes.stg_trips")
        print(f"rows   : {rows}")
        print(f"trips  : {trips}")

    elif what == "fct":
        rows, trips, money = one("SELECT count(*), count(DISTINCT trip_id), sum(money) FROM bikes.fct_trips")
        ended = one("SELECT count(DISTINCT id) FROM raw.trips WHERE ended_at IS NOT NULL")[0]
        paid = one("SELECT cast(sum(amount_piasters) / 100.0 AS DECIMAL(12, 2)) FROM raw.payments")[0]
        print(f"rows   : {rows}")
        print(f"trips  : {trips}, and the source has {ended} that ended")
        print(f"money  : {money}, and the source has {paid}")
        print("SAME" if (rows, trips, money) == (ended, ended, paid) else "NOT THE SAME")
    else:
        print("STOPPED: type raw, stg or fct after the name of this file.")
        sys.exit(1)
'''

ASK = '''# Answers one question of the company: python ask.py 1
# Each question is one file in questions/. Its first line is the question itself. It reads the marts, and nothing else.
import sys

from pathlib import Path

import duckdb

path = Path("questions", f"{sys.argv[1] if len(sys.argv) == 2 else 0}.sql")
if not path.is_file():
    print("STOPPED: type the number of a question after the name of this file.")
    sys.exit(1)
text = path.read_text(encoding="utf-8")
try:
    with duckdb.connect("warehouse.duckdb", read_only=True) as bikes:
        asked = bikes.execute(text)
        names = [column[0] for column in asked.description]
        rows = [names] + [[str(value) for value in row] for row in asked.fetchall()]
except duckdb.Error as error:
    print("STOPPED: " + str(error).splitlines()[0].encode("ascii", "backslashreplace").decode())

    sys.exit(1)
print(text.splitlines()[0].lstrip("- "))
wide = [max(len(row[place]) for row in rows) for place in range(len(names))]
for row in rows:
    print("  ".join(value.ljust(width) for value, width in zip(row, wide)).rstrip())
'''

DICTIONARY = '''# Writes docs/dictionary.md from what dbt knows: type dbt docs generate first, then python dictionary.py
# Nobody writes dictionary.md by hand. The words come from the yml files, and the types come from the warehouse.
import json
from pathlib import Path

catalog, manifest = [json.loads(Path("target", name).read_text(encoding="utf-8")) for name in ("catalog.json", "manifest.json")]
lines, columns, empty = ["# Data dictionary", "", "dictionary.py writes this file. Change the yml files, and not this one."], 0, 0
for key in sorted(catalog["nodes"]):
    said = manifest["nodes"][key]

    if said["resource_type"] != "model" or not said["path"].startswith("marts"):
        continue
    lines += ["", f"## {said['name']}", "", said["description"] or "(nobody wrote it)", "", "| column | type | meaning |", "| --- | --- | --- |"]
    for name, column in catalog["nodes"][key]["columns"].items():
        meaning = said["columns"].get(name, {}).get("description", "")
        lines.append(f"| {name} | {column['type']} | {meaning or '(nobody wrote it)'} |")
        columns += 1
        empty += not meaning
Path("docs", "dictionary.md").write_text("\\n".join(lines) + "\\n", encoding="utf-8", newline="\\n")
print(f"columns         : {columns}")
print(f"with no meaning : {empty}")
'''

NIGHT = """# The night of the bikes: bash night.sh
# set -e means: when one line fails, the lines after it do not run.
set -e

dbt source freshness
dbt build
echo "The answers are ready"
"""

ERD = """# The star of the bikes

One row of FCT_TRIPS is one trip that ended.

```mermaid
erDiagram
    FCT_TRIPS {
        int trip_id PK
        int member_id FK
        int station_id FK
        date day FK

        int start_hour
        int minutes
        decimal money
    }
    DIM_MEMBERS {
        int member_id PK
        string plan
        date joined_on
    }
    DIM_STATIONS {
        int station_id PK
        string station_name
        string area
    }
    DIM_DATES {
        date day PK

        string weekday
        boolean is_weekend
    }
    DIM_MEMBERS ||--o{ FCT_TRIPS : "rides"
    DIM_DATES ||--o{ FCT_TRIPS : "happens on"
```
"""

README = """# Bike warehouse

A small company rents bikes from six stations. This project turns its raw tables into four tables that answer questions.
The company and its data are made up.

## The answers, for November 2026
1. Which station brings the most money? TODO
2. At which hour do people take the most bikes? TODO

3. Do monthly members ride longer? TODO
4. Is the weekend busier than the other days? TODO

## Run it
It needs Python 3.14 and Git Bash.

    python -m venv .venv
    source .venv/Scripts/activate
    python -m pip install -r needs.txt
    python load_raw.py 1
    python load_raw.py 2
    dbt build
    python ask.py 1

## Read it
- docs/erd.md : the star, as a picture

- docs/dictionary.md : each column, with its type and its meaning
- docs/decisions.md : what was decided, and why
"""

DECISIONS = """# Decisions

## The grain
What    : One row of fct_trips is one trip that ended.
Why     : Each question asks about trips, and a trip with no end has no minutes and no money yet.
Instead : One row for each payment. Then a trip with two payments is counted two times.

## The trips of a member who left
What    : They go to the member -1, whose plan is unknown.
Instead : Leave them out. Then the money is not the money of the source.
"""


SOURCES = """# The tables that somebody else fills. dbt reads them, and never builds them.
sources:
  - name: raw
    tables:
      - name: stations
      - name: members
      - name: trips
      - name: payments
"""

STG_STATIONS = """-- One row for each station. The names have one spelling.
select
    id as station_id,
    upper(left(trim(name), 1)) || lower(substr(trim(name), 2)) as station_name,
    area
from {{ source('raw', 'stations') }}

"""

STG_MEMBERS = """-- One row for each member, with the plan of today.
select
    id as member_id,
    plan,
    joined_on
from {{ source('raw', 'members') }}
"""

STG_TRIPS = """-- One row for each trip that ended. The app sometimes sends a trip two times, so distinct is here.
select distinct
    id as trip_id,
    member_id,
    station_id,
    cast(started_at as date) as day,

    hour(started_at) as start_hour,
    date_diff('minute', started_at, ended_at) as minutes,
    loaded_at
from {{ source('raw', 'trips') }}
"""

STG_PAYMENTS = """-- One row for each payment. A trip can have two of them. The amount is in pounds.
select
    trip_id,
    method,
    cast(amount_piasters / 100.0 as decimal(12, 2)) as amount
from {{ source('raw', 'payments') }}
"""

TRIP_MONEY = """-- One row for each trip, with all its payments together.
select

    trip_id,
from {{ ref('stg_payments') }}
"""

FCT_TRIPS = """-- One row for each trip that ended. Nothing in this file may change that.
select
    trips.trip_id,
    trips.member_id,
    trips.station_id,
    trips.day,
    trips.start_hour,
    trips.minutes,
    paid.amount as money,
    trips.loaded_at
from {{ ref('stg_trips') }} as trips
left join {{ ref('stg_payments') }} as paid on paid.trip_id = trips.trip_id

"""

FRESH_SOURCES = """# The tables that somebody else fills. dbt reads them, and never builds them.
sources:
  - name: raw
    config:
      loaded_at_field: loaded_at
      freshness:
    tables:
      - name: trips
      - name: payments
      - name: stations
        config: {freshness: null}
      - name: members
        config: {freshness: null}
"""


DIM_MEMBERS = """-- One row for each member.
select member_id, plan, joined_on
from {{ ref('stg_members') }}
"""

MARTS = """# What we promise about the marts, and what their columns mean.
models:
  - name: fct_trips
    description: One row for each trip that ended.
    columns:
      - name: trip_id
        description: The number of the trip in the app.
        data_tests: [unique, not_null]
      - name: member_id
        data_tests:

          - relationships:
              arguments:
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
      - name: minutes
      - name: money
      - name: loaded_at

  - name: dim_members
    description: One row for each member, and one more for the members who are not known.
    columns:
      - name: member_id
        data_tests: [unique, not_null]
      - name: plan
        data_tests:
          - accepted_values:
              arguments: {values: ['monthly', 'pay as you go', 'unknown']}
      - name: joined_on
  - name: dim_stations
    description: One row for each station.
    columns:
      - name: station_id
        data_tests: [unique, not_null]
      - name: station_name

      - name: area
  - name: dim_dates
    description: One row for each day of November 2026, with trips or without.
    columns:
      - name: day
        data_tests: [unique, not_null]
      - name: weekday
      - name: is_weekend
"""

Q1 = """-- Which station brings the most money?
select stations.station_name, count(*) as trips, sum(trips.money) as pounds
from bikes.fct_trips as trips
join bikes.dim_stations as stations on stations.station_id = trips.station_id
group by stations.station_name
order by pounds desc

"""

Q2 = """-- At which hour do people take the most bikes?
select start_hour, count(*) as trips
from bikes.fct_trips
group by start_hour
order by trips desc
limit 3
"""

Q3 = """-- Do monthly members ride longer?
select members.plan, count(*) as trips, round(avg(trips.minutes), 1) as minutes
from bikes.fct_trips as trips
join bikes.dim_members as members on members.member_id = trips.member_id
group by members.plan
order by trips desc

"""

TASK = """# Bike warehouse: the task
Before anything else, in bike-warehouse, with the internet on. It brings three libraries, and it can take some minutes:
  git init -b main
  python -m venv .venv
  source .venv/Scripts/activate
  python -m pip install -r needs.txt
In every new window, type source .venv/Scripts/activate first.

## Part one: the other two points of the star
1. models/marts/dim_stations.sql : one row for each station, from stg_stations.
   The columns : station_id, station_name, area
2. models/marts/dim_dates.sql : one row for each day of November 2026, with trips or without.
   The columns : day, weekday, is_weekend
   weekday is the name, like Friday. is_weekend is true on Friday and on Saturday.

   DuckDB makes days with range(first day, day it stops before, interval 1 day), dayname(day) and dayofweek(day).
Then : dbt build, python ask.py 1, commit, python ../check_bikes.py 1

## Part two: finish it, as if you sent it to a company
1. questions/4.sql : Is the weekend busier than the other days?
   The columns : is_weekend, trips_per_day. All the trips of these days, divided by the number of these days, with one decimal.
   A day on which nobody took a bike is a day too.
2. models/marts/marts.yml : each column of the marts has a description, in three words or more.
   Then : dbt docs generate, python dictionary.py
3. docs/decisions.md : two more decisions, so there are four. Each has What, Why and Instead.
   Ideas : why fct_trips is incremental, why dim_members is not, why a day with no trips is in dim_dates.
4. README.md : write the four answers in place of TODO.
Then : bash night.sh, commit, python ../check_bikes.py 2

## Then make it yours
Send it to GitHub, as in lecture four. After that, do it again alone with data of your own: three questions, one grain, one star.

"""

files = {
    "TASK.md": TASK, "README.md": README, "needs.txt": NEEDS, ".gitignore": IGNORE, "dbt_project.yml": PROJECT_YML, "profiles.yml": PROFILES,
    "load_raw.py": LOAD, "look.py": LOOK, "ask.py": ASK, "dictionary.py": DICTIONARY, "night.sh": NIGHT,
    "docs/erd.md": ERD, "docs/decisions.md": DECISIONS,
    "questions/1.sql": Q1, "questions/2.sql": Q2, "questions/3.sql": Q3,
    "models/staging/sources.yml": SOURCES,
    "models/staging/stg_stations.sql": STG_STATIONS, "models/staging/stg_members.sql": STG_MEMBERS,
    "models/staging/stg_trips.sql": STG_TRIPS, "models/staging/stg_payments.sql": STG_PAYMENTS,
    "later/int_trip_money.sql": TRIP_MONEY, "later/fct_trips.sql": FCT_TRIPS, "later/dim_members.sql": DIM_MEMBERS, "later/marts.yml": MARTS, "later/sources.yml": FRESH_SOURCES,
    "models/intermediate/.gitkeep": "", "models/marts/.gitkeep": "",
}

if PROJECT.exists():
    print("STOPPED: bike-warehouse is already here. Nothing was changed.")

    sys.exit(1)
for name, text in files.items():
    path = PROJECT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="ascii", newline="\n")
print("Made  : bike-warehouse")
print("Data  : made up, seed 2027")
