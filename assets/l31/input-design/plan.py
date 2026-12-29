# Reads config.json and a list of tables, and says what one night would move. It moves nothing: python plan.py loads.csv
import csv
import json
import subprocess
import sys

try:
    with open("config.json", encoding="utf-8") as file:
        config = json.load(file)
except json.JSONDecodeError as error:
    sys.exit(f"STOPPED  config.json, line {error.lineno}: a comma, a quote or a brace is missing")
with open(sys.argv[1], encoding="utf-8", newline="") as file:
    rows = list(csv.DictReader(file))
print(f"PLAN  from {config['source']} to {config['target']}, in the database {config['database']}")


def ask(question):
    done = subprocess.run(["psql", "-X", "-w", "-d", config["database"], "-At", "-c", question], capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        print("STOPPED: " + ascii((done.stderr.strip().splitlines() or ["psql did not answer"])[0]))
        sys.exit(1)
    return done.stdout.strip()


everything = moved = 0
for row in rows:
    table = f"{config['source']}.{row['table']}"
    lines = int(ask(f"SELECT count(*) FROM {table}"))
    if row["pattern"] == "full":
        tonight, how = lines, "all of it"
    else:
        column = row["watermark"]
        last = f"SELECT max(id) FROM yesterday.{row['table']}" if column.endswith("_id") else f"SELECT until FROM yesterday.data_until WHERE table_name = '{row['table']}'"
        tonight, how = int(ask(f"SELECT count(*) FROM {table} WHERE {column} > ({last})")), f"new since last night, by {column}"
    print(f"{row['pattern']:<12} {row['table']:<9} {tonight:>7} of {lines:>7} lines, {how}")
    everything += lines
    moved += tonight
if rows:
    print(f"tonight      {moved} lines, and not {everything}")
