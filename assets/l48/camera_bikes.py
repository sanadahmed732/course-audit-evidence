# FOR THE RECORDING ONLY. It holds the answers of the exercises, so do not give this file to learners.
# Puts the answers in bike-warehouse, with one mistake that is there on purpose, and commits them. Run it from inside bike-warehouse, with .venv on:
#   python ../camera_bikes.py 1   before page p19
#   python ../camera_bikes.py 2   before page q18
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "bike-warehouse"

files = {
    # Line 8 of dim_dates.sql is wrong on purpose: range stops before its second day, so 30 November is lost. Page p19 repairs it.
    "1": {
        "models/marts/dim_stations.sql": """-- One row for each station.
select station_id, station_name, area
from {{ ref('stg_stations') }}
""",
        "models/marts/dim_dates.sql": """-- One row for each day of November 2026, with trips or without.
select
    cast(day as date) as day,
    dayname(day) as weekday,
    dayofweek(day) in (5, 6) as is_weekend
from range(
    date '2026-11-01',
    date '2026-11-30',
    interval 1 day
) as days(day)
""",
    },
    # Line 6 of questions/4.sql is wrong on purpose: a join leaves out the day with no trips. Page q18 repairs it.
    "2": {
        "questions/4.sql": """-- Is the weekend busier than the other days?
select
    dates.is_weekend,
    round(count(trips.trip_id) / count(distinct dates.day), 1) as trips_per_day
from bikes.dim_dates as dates
join bikes.fct_trips as trips on trips.day = dates.day
group by dates.is_weekend
order by dates.is_weekend
""",
    },
}
# The words that are still missing in marts.yml, by table and column.
MEANINGS = {
    "fct_trips": {"member_id": "The member who took the bike, or -1.", "money": "Pounds paid for the trip, all payments together.", "loaded_at": "When the trip arrived here, in UTC."},
    "dim_members": {"member_id": "The number of the member, or -1.", "plan": "How the member pays today.", "joined_on": "The day of joining, empty for -1."},
    "dim_stations": {"station_id": "The number of the station in the app.", "station_name": "The name, with one spelling.", "area": "The part of the city."},
    "dim_dates": {"day": "One day of November 2026.", "weekday": "The name of the day, like Friday.", "is_weekend": "True on Friday and on Saturday."},
}
ANSWERS = {
    "most money? TODO": "most money? Corniche, with 10275.50 pounds from 470 trips.",
    "most bikes? TODO": "most bikes? 17, with 327 trips. 18 comes next.",
    "ride longer? TODO": "ride longer? No. A trip is 21.8 minutes for them, and 44.1 for the others.",
    "other days? TODO": "other days? No. It has 48.8 trips a day, and the other days have 52.3.",
}
MORE = """
## fct_trips is incremental, and the dimensions are not
What    : A load adds its own trips to fct_trips. dbt builds the dimensions again each time.
Why     : Trips grow every day. Stations and members are some tens of rows, and they take no time.
Instead : Build everything again each night. It is simpler, and it is right as long as the data is small.

## A day with no trips is in dim_dates
What    : dim_dates has all the 30 days, and it does not read fct_trips.
Why     : 13 November had no trips. An average that forgets it makes the weekend look busier.
Instead : Take the days from fct_trips. Then a quiet day is never seen.
"""
messages = {"1": "Add the stations and the days", "2": "Answer question four and finish the words"}


def run(*words):
    done = subprocess.run(words, cwd=PROJECT, capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        print("STOPPED: " + ascii((done.stderr or done.stdout).strip()[-600:]))
        sys.exit(1)


def finish_words():
    """marts.yml, decisions.md and README.md have work of the pages before in them, so they are filled and not replaced."""
    path, table, lines = PROJECT / "models" / "marts" / "marts.yml", "", []
    old = path.read_text(encoding="utf-8").splitlines()
    for place, line in enumerate(old):
        lines.append(line)
        name = line.strip().removeprefix("- name: ")
        if line.startswith("  - name: "):
            table = name
        elif line.startswith("      - name: ") and name in MEANINGS[table] and "description:" not in "".join(old[place + 1:place + 2]):
            lines.append(f"        description: {MEANINGS[table][name]}")
    path.write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")
    path = PROJECT / "docs" / "decisions.md"
    text = path.read_text(encoding="utf-8")
    path.write_text(text if MORE in text else text + MORE, encoding="ascii", newline="\n")
    path = PROJECT / "README.md"
    text = path.read_text(encoding="utf-8")
    for before, after in ANSWERS.items():
        text = text.replace(before, after)
    path.write_text(text, encoding="ascii", newline="\n")
    run(sys.executable, "-c", "from dbt.cli.main import cli; cli()", "docs", "generate")
    run(sys.executable, "dictionary.py")


if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not PROJECT.is_dir():
    print("STOPPED: there is no bike-warehouse here.")
    sys.exit(1)
if sys.argv[1] == "2" and not (PROJECT / "models" / "marts" / "marts.yml").is_file():
    print("STOPPED: there is no models/marts/marts.yml yet. Record page q04 first.")
    sys.exit(1)
for name, text in files[sys.argv[1]].items():
    (PROJECT / name).write_text(text, encoding="ascii", newline="\n")
if sys.argv[1] == "2":
    finish_words()
run("git", "add", ".")
run("git", "commit", "--allow-empty", "-m", messages[sys.argv[1]])
print("Ready to record")
