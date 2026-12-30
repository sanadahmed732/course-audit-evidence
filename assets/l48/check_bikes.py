# Checks the bike warehouse of lecture forty-eight. Run it from inside bike-warehouse, with .venv on:
#   python ../check_bikes.py 1
#   python ../check_bikes.py 2
# It copies your project to a new folder with trips of its own, runs dbt there, and removes the folder at the end.
# It never changes your files or your warehouse.duckdb. Screen output is ASCII only.
import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

MARTS = {
    "fct_trips": ["trip_id", "member_id", "station_id", "day", "start_hour", "minutes", "money", "loaded_at"],

    "dim_members": ["member_id", "plan", "joined_on"],
    "dim_stations": ["station_id", "station_name", "area"],
    "dim_dates": ["day", "weekday", "is_weekend"],
}
# The day in November and the number of trips on it. On most days nobody rides, and the weekend has 12 trips in 8 days.
TRIPS = {1: 4, 6: 8, 7: 4, 10: 3, 17: 4}
not_ready = []


def show(name, problems):
    print(f"{'WRONG' if problems else 'OK':<8} {name}", flush=True)
    for line in problems:
        print("         " + str(line).encode("ascii", "backslashreplace").decode()[:140], flush=True)
    if problems:
        not_ready.append(name)



def run_dbt(place, *words):
    """Run one dbt command. It gives back the lines that say what is wrong, or nothing."""
    done = subprocess.run([sys.executable, "-c", "from dbt.cli.main import cli; cli()", *words], cwd=place, capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode == 0:
        return []
    said = [re.sub(r"^\d\d:\d\d:\d\d\s*", "", line).strip() for line in (done.stdout + done.stderr).splitlines()]
    wanted = [line for line in said if line and "Encountered" not in line and "partial parsing" not in line and "Completed with" not in line and not line.startswith(("File ", "Done.", "compiled code"))
              and re.search(r"rror|ERROR\]|not found|not valid|line \d+|required|Got \d+ result", line) and not re.match(r"\d+ of \d+", line)]
    return ["dbt stopped :"] + (list(dict.fromkeys(wanted))[:4] or said[-3:])


def ask(place, question):
    with duckdb.connect(str(place / "warehouse.duckdb"), read_only=True) as bikes:
        return bikes.execute(question).fetchall()



def change(place, *lines):
    with duckdb.connect(str(place / "warehouse.duckdb")) as bikes:
        for line in lines:
            bikes.execute(line)


def raw_tables(place):
    """The raw tables of the checker: 23 trips that ended, one that did not, one that comes two times, and one of a member who left."""
    (place / "warehouse.duckdb").unlink(missing_ok=True)
    stamp = datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0) - timedelta(hours=30)
    trips, payments, number = [], [], 0
    for day, many in TRIPS.items():
        for _ in range(many):
            number += 1
            start = datetime(2026, 11, day, 8 + number % 9)

            trips.append((number, 99 if number == 5 else 1 + number % 3, 7 + number % 2, start, start + timedelta(minutes=10 + number), stamp))
            payments += [(number, "cash", 1000, stamp)] + ([(number, "wallet", 250, stamp)] if number % 4 == 0 else [])
    trips += [trips[2], (90, 1, 7, datetime(2026, 11, 10, 9), None, stamp)]
    with duckdb.connect(str(place / "warehouse.duckdb")) as bikes:
        bikes.execute("CREATE SCHEMA raw")
        bikes.execute("CREATE TABLE raw.stations AS SELECT * FROM (VALUES (7, ' east gate', 'East'), (8, 'WEST GATE ', 'West'), (9, 'New gate', 'West')) AS here(id, name, area)")
        bikes.execute("CREATE TABLE raw.members AS SELECT * FROM (VALUES (1, 'monthly', date '2026-01-01'), (2, 'pay as you go', date '2026-02-01'), (3, 'monthly', date '2026-03-01')) AS here(id, plan, joined_on)")
        bikes.execute("CREATE TABLE raw.trips (id INTEGER, member_id INTEGER, station_id INTEGER, started_at TIMESTAMP, ended_at TIMESTAMP, loaded_at TIMESTAMP)")
        bikes.execute("CREATE TABLE raw.payments (trip_id INTEGER, method VARCHAR, amount_piasters INTEGER, loaded_at TIMESTAMP)")
        bikes.executemany("INSERT INTO raw.trips VALUES (?, ?, ?, ?, ?, ?)", trips)
        bikes.executemany("INSERT INTO raw.payments VALUES (?, ?, ?, ?)", payments)


def columns_of(place, table):
    return [row[0] for row in ask(place, f"SELECT column_name FROM duckdb_columns() WHERE schema_name = 'bikes' AND table_name = '{table}' ORDER BY column_index")]



def wrong_columns(place, table):
    if not columns_of(place, table):
        return [f"There is no table {table} after dbt run"]
    if sorted(columns_of(place, table)) != sorted(MARTS[table]):
        return ["Expected : " + ", ".join(MARTS[table]), "Yours    : " + ", ".join(columns_of(place, table))]
    return []


def star(place):
    """Part one: the fact and the two dimensions, on the trips of the checker."""
    missing = [name for name in ("dim_stations", "dim_dates") if not Path(f"models/marts/{name}.sql").is_file()]
    raw_tables(place)
    problem = run_dbt(place, "run")
    fact = stations = dates = problem
    if not problem:

        fact = wrong_columns(place, "fct_trips")
        if not fact:
            rows, trips, money = ask(place, "SELECT count(*), count(DISTINCT trip_id), sum(money) FROM bikes.fct_trips")[0]
            if (rows, trips) != (23, 23):
                fact = ["23 trips ended, and some of them have two payments", "Expected : 23 rows", f"Yours    : {rows}"]
            elif float(money) != 242.5:
                fact = ["Expected : 242.50 pounds", f"Yours    : {money}"]
    if "dim_stations" in missing:
        stations = ["There is no models/marts/dim_stations.sql"]
    elif not problem:
        stations = wrong_columns(place, "dim_stations")
        if not stations:
            got = ask(place, "SELECT station_id, station_name, area FROM bikes.dim_stations ORDER BY station_id")
            want = [(7, "East gate", "East"), (8, "West gate", "West"), (9, "New gate", "West")]
            if got != want:
                stations = [f"Expected : {want}", f"Yours    : {got}"]

    if "dim_dates" in missing:
        dates = ["There is no models/marts/dim_dates.sql"]
    elif not problem:
        dates = wrong_columns(place, "dim_dates") or days(place)
    return fact, stations, dates


def days(place):
    got = ask(place, "SELECT cast(day AS DATE), weekday, is_weekend FROM bikes.dim_dates ORDER BY 1")
    want = [date(2026, 11, number) for number in range(1, 31)]
    here = [row[0] for row in got]
    lost, more = [day for day in want if day not in here], [day for day in here if day not in want]
    if lost or more or len(here) != 30:
        problems = ["Expected : 30 rows, one for each day of November 2026", f"Yours    : {len(here)}"]
        return problems + ([f"Not here : {lost[0]}" + (f", and {len(lost) - 1} more" if len(lost) > 1 else "")] if lost else [f"Too many : {more[0]}"] if more else [])
    for day, weekday, weekend in got:

        if weekday != day.strftime("%A"):
            return [f"{day} is a {day.strftime('%A')}", f"Yours    : {weekday}"]
        if weekend is not (day.weekday() in (4, 5)):
            return [f"{day} is a {weekday}", f"Expected : is_weekend {day.weekday() in (4, 5)}", f"Yours    : is_weekend {weekend}"]
    return []


def whole_project(place):
    """Part two: dbt build on the trips of the checker, then one more load."""
    raw_tables(place)
    problem = run_dbt(place, "build")
    if problem:
        return problem
    stamp = datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0) - timedelta(hours=1)
    change(place, f"INSERT INTO raw.trips VALUES (60, 2, 9, '2026-11-30 09:00:00', '2026-11-30 09:20:00', '{stamp}')", f"INSERT INTO raw.payments VALUES (60, 'cash', 1500, '{stamp}')",
           "UPDATE raw.trips SET ended_at = ended_at + interval 60 minute WHERE id = 1")

    problem = run_dbt(place, "build")
    if problem:
        return problem
    rows = ask(place, "SELECT count(*) FROM bikes.fct_trips")[0][0]
    if rows != 24:
        return ["After one more load with one trip", "Expected : 24 rows in fct_trips", f"Yours    : {rows}"]
    if ask(place, "SELECT minutes FROM bikes.fct_trips WHERE trip_id = 1") != [(11,)]:
        return ["fct_trips read the old load again. Is it incremental, with its where?"]
    if ask(place, "SELECT member_id FROM bikes.fct_trips WHERE trip_id = 5") != [(-1,)]:
        return ["Trip 5 is of a member who left. Its member_id has to be -1"]
    return []


def question(place):
    """Part two: question 4, before the last load is there."""
    if not Path("questions/4.sql").is_file():

        return ["There is no questions/4.sql"]
    raw_tables(place)
    problem = run_dbt(place, "run", "--full-refresh")
    if problem:
        return problem
    try:
        with duckdb.connect(str(place / "warehouse.duckdb"), read_only=True) as bikes:
            asked = bikes.execute(Path("questions/4.sql").read_text(encoding="utf-8"))
            names, rows = [column[0] for column in asked.description], asked.fetchall()
    except duckdb.Error as error:
        return [str(error).splitlines()[0]]
    if names != ["is_weekend", "trips_per_day"]:
        return ["Expected : is_weekend, trips_per_day", "Yours    : " + ", ".join(names)]
    got = dict(rows)
    for weekend, name, want in ((True, "12 trips on the 8 days of the weekend", 1.5), (False, "11 trips on the 22 other days", 0.5)):
        if got.get(weekend) is None or abs(float(got[weekend]) - want) > 0.05:

            return [name, f"Expected : {want}", f"Yours    : {got.get(weekend, 'not here')}"]
    return []


def meanings():
    """Part two: the descriptions of the marts, and the dictionary that comes out of them."""
    said = {}
    for path in Path("models/marts").glob("*.yml"):
        for model in (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get("models") or []:
            said[model["name"]] = {column["name"]: str(column.get("description") or "") for column in model.get("columns") or []}
    short = [f"{table}.{column}" for table, columns in MARTS.items() for column in columns if len(said.get(table, {}).get(column, "").split()) < 3]
    if short:
        return [f"Columns with no description of three words or more : {len(short)}", "The first : " + ", ".join(short[:3])]
    path = Path("docs/dictionary.md")
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    old = [f"{table}.{column}" for table, columns in said.items() for column, words in columns.items() if words not in text]

    if not text or old:
        return ["docs/dictionary.md is old, or it is not here. Type dbt docs generate, then python dictionary.py"]
    return []


def decisions():
    path = Path("docs/decisions.md")
    parts = path.read_text(encoding="utf-8").split("\n## ")[1:] if path.is_file() else []
    if len(parts) < 4:
        return ["Expected : 4 decisions, each under a line that starts with ##", f"Yours    : {len(parts)}"]
    for part in parts:
        for word in ("What", "Why", "Instead"):
            line = re.search(rf"^{word}\s*:(.*)$", part, re.M)
            if not line or len(line[1].split()) < 4:
                return [f"{part.splitlines()[0]} : there is no {word}, or it has fewer than four words"]
    return []



def readme():
    text = Path("README.md").read_text(encoding="utf-8") if Path("README.md").is_file() else ""
    left = [line for line in text.splitlines() if "TODO" in line]
    if not text or left:
        return left[:2] or ["There is no README.md"]
    lost = [number for number in "1234" if not re.search(rf"^{number}\. .+\? \S+ \S+", text, re.M)]
    return [f"Question {lost[0]} has no answer after its question mark"] if lost else []


def saved():
    if not Path(".git").exists():
        return ["There is no Git repository here"]
    done = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], capture_output=True, encoding="utf-8", errors="replace")
    names = [one[3:].strip('\"') for one in done.stdout.splitlines()]

    return ["Not committed : " + ", ".join(names[:6])] if names else []


reader = argparse.ArgumentParser(prog="check_bikes.py", description="Check the bike warehouse of lecture forty-eight")
reader.add_argument("part", type=int, choices=(1, 2), help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("dbt_project.yml").exists():
    print("NOT READY: this is not bike-warehouse. Check pwd.")
    sys.exit(1)
try:
    import dbt.cli.main  # noqa: F401
    import duckdb
    import yaml
except ImportError as error:
    print(f"NOT READY: this Python has no {error.name}. Type source .venv/Scripts/activate, then ask again.")

    sys.exit(1)

root = Path(tempfile.mkdtemp(prefix="check_bikes_"))
try:
    place = root / "bike-warehouse"
    shutil.copytree(".", place, ignore=shutil.ignore_patterns(".venv", ".git", "target", "logs", "later", "*.duckdb", "*.wal", "__pycache__"))
    if part == 1:
        for name, problems in zip(("fct_trips.sql", "dim_stations.sql", "dim_dates.sql"), star(place)):
            show(name, problems)
    else:
        show("dbt build", whole_project(place))
        show("questions/4.sql", question(place))
        show("marts.yml", meanings())
        show("decisions.md", decisions())
        show("README.md", readme())
finally:

    shutil.rmtree(root, ignore_errors=True)
show("Git", saved())
if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
print("READY")