# Runs the design. It decides nothing by itself: the settings are in config.json, and the pattern of each table is in loads.csv.
#   python run.py --first     brings all the old orders, a few days at a time, and writes a checkpoint after each step
#   python run.py             one night: each table by its pattern
#   --break-at 5 breaks step 5 on purpose, after its load and before it is finished
import argparse
import csv
import json
import subprocess
import sys
from datetime import datetime, timedelta

reader = argparse.ArgumentParser(prog="run.py", description="Run the pipeline of lecture thirty-one")
reader.add_argument("--first", action="store_true", help="the first load, step by step")
reader.add_argument("--break-at", type=int, default=0, metavar="STEP", help="break this step on purpose")
words = reader.parse_args()
try:
    with open("config.json", encoding="utf-8") as file:
        config = json.load(file)
except json.JSONDecodeError as error:
    sys.exit(f"STOPPED  config.json, line {error.lineno}: a comma, a quote or a brace is missing")
with open("loads.csv", encoding="utf-8", newline="") as file:
    loads = list(csv.DictReader(file))


def psql(*parts, **values):
    # Everything in one call is one transaction: all of it stays, or nothing of it.
    command = ["psql", "-X", "-w", "-q", "-At", "-1", "-v", "ON_ERROR_STOP=1", "-d", config["database"], "-v", f"source={config['source']}", "-v", f"target={config['target']}"]
    for name, value in values.items():
        command += ["-v", f"{name}={value}"]
    done = subprocess.run(command + list(parts), capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        lines = [line for line in done.stderr.splitlines() if "ERROR" in line or "error" in line] or ["psql did not answer"]
        print("STOPPED  " + ascii(lines[0].partition("ERROR:")[2].strip() or lines[0])[1:-1])
        sys.exit(1)
    return done.stdout.strip()


def full(name):
    print(f"full         {name:<9} {psql('-f', 'load_full.sql', name=name):>6} lines")


def new_orders(after, until, *more):
    count = psql("-f", "extract.sql", "-f", "transform.sql", "-f", "load_new.sql", "-c", "SELECT count(*) FROM work.new_orders", *more, after=after, until=until)
    return count.splitlines()[-1]


if words.first:
    full("branches")
    until = datetime.fromisoformat(psql("-c", f"SELECT max(written_at) FROM {config['source']}.orders"))
    start = datetime.fromisoformat(config["start_from"])
    done = psql("-c", "SELECT done_until FROM control.checkpoints WHERE job = 'first orders'")
    if done:
        print(f"CHECKPOINT   {done[:16]} is done, so we go on from there")
    step = 0
    while start < until:
        step += 1
        end = min(start + timedelta(days=config["days_a_step"]), until)
        if not done or end > datetime.fromisoformat(done):
            more = ["-c", "DO $$ BEGIN RAISE EXCEPTION 'broken on purpose'; END $$"] if step == words.break_at else []
            print(f"step {step:>2}      {start:%Y-%m-%d} to {end:%Y-%m-%d}", end=" ", flush=True)
            lines = new_orders(start, end, "-c", f"INSERT INTO control.checkpoints VALUES ('first orders', '{end}') ON CONFLICT (job) DO UPDATE SET done_until = EXCLUDED.done_until", "-c", "SELECT count(*) FROM work.new_orders", *more)
            print(f"{lines:>6} lines")
        start = end
    print("FINISHED")
    sys.exit()

for row in loads:
    if row["pattern"] == "full":
        full(row["table"])
    else:
        after = psql("-c", f"SELECT watermark FROM control.watermarks WHERE table_name = '{row['table']}'")
        if after == "-infinity":
            print(f"STOPPED  {row['table']} has no first load yet: python run.py --first")
            sys.exit(1)
        print(f"incremental  {row['table']:<9} {new_orders(after, 'infinity'):>6} lines after {after[:16]}")
print("FINISHED")
