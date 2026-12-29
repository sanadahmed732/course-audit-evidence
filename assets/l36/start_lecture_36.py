"""Lecture 36 start script. Run off camera: python start_lecture_36.py
Builds the folder lecture-36 next to this file. --reset rebuilds it."""
import json
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent / "lecture-36"
HEAD = "customer_id,name,city,phone,updated_at"

MONDAY = [
    "1,Mona Ali,Tanta,01001112233,2026-12-21 09:00:00",
    "2,Karim Adel,Zifta,01002223344,2026-12-21 09:10:00",
    "3,Salma Nabil,Cairo,01003334455,2026-12-21 09:20:00",
    "4,Omar Fathy,Mansoura,01004445566,2026-12-21 09:30:00",
    "5,Huda Samir,Tanta,01005556677,2026-12-21 09:40:00",
]
TUESDAY = [
    MONDAY[0],
    "2,Karim Adel,Alexandria,01002223344,2026-12-22 15:40:00",
    "3,Salma Nabil,Cairo,01009998877,2026-12-21 09:20:00",
    MONDAY[4],
    "6,Youssef Hany,Zifta,01006667788,2026-12-22 11:20:00",
]


def row(line):
    return dict(zip(HEAD.split(","), line.split(",")))


def change_log():
    karim, karim_cairo = row(MONDAY[1]), row(MONDAY[1])
    karim_cairo.update(city="Cairo", updated_at="2026-12-22 10:05:00")
    guest = row("7,Test Guest,Cairo,01007778899,2026-12-22 13:00:00")
    steps = [
        ("u", karim, karim_cairo),
        ("c", None, row(TUESDAY[4])),
        ("u", row(MONDAY[2]), row(TUESDAY[2])),
        ("c", None, guest),
        ("u", karim_cairo, row(TUESDAY[1])),
        ("d", row(MONDAY[3]), None),
        ("d", guest, None),
    ]
    events = []
    for pos, (op, before, after) in enumerate(steps, start=1001):
        key = (after or before)["customer_id"]
        events.append({"pos": pos, "op": op, "key": key,
                       "before": before, "after": after})
    return events + events[-2:]  # the last two are delivered twice


# A line that starts with @page@ is typed on that page, so it is left out.
SCRIPTS = {
"watermark_pull.py": '''import csv

mark = "2026-12-21 18:00:00"

with open("data/tuesday.csv", encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))

# keep only the rows that changed after the mark
@p06@newer = [r for r in rows if r["updated_at"] > mark]

print("rows read   :", len(rows))
print("rows pulled :", len(newer))
for r in newer:
    print("  customer", r["customer_id"], r["name"], "-", r["city"])
''',
"snapshot_diff.py": '''import csv


def load(path):
    with open(path, encoding="utf-8", newline="") as f:
        return {r["customer_id"]: r for r in csv.DictReader(f)}


old = load("data/monday.csv")
new = load("data/tuesday.csv")
both = old.keys() & new.keys()

# compare the two days by key
@p10@inserted = new.keys() - old.keys()
@p10@deleted = old.keys() - new.keys()
@p10@updated = {k for k in both if old[k] != new[k]}

print("inserted :", sorted(inserted))
print("deleted  :", sorted(deleted))
print("updated  :", sorted(updated))
''',
"apply_changes.py": '''import json
import os

TARGET = "data/target.json"

with open(TARGET, encoding="utf-8") as f:
    target = json.load(f)
with open("data/change_log.jsonl", encoding="utf-8") as f:
    events = [json.loads(line) for line in f]

rows = target["rows"]
applied = skipped = 0

for event in events:
    # was this position applied before?
@p19@    seen = event["pos"] <= target["last_pos"]
    if seen:
        skipped += 1
        continue
    if event["op"] == "d":
        rows.pop(event["key"], None)
    else:
        rows[event["key"]] = event["after"]
    # remember how far we got
@p19@    target["last_pos"] = event["pos"]
    applied += 1

# rows and position are saved together, in one replace
with open(TARGET + ".tmp", "w", encoding="utf-8", newline="\\n") as f:
    json.dump(target, f, indent=2)
os.replace(TARGET + ".tmp", TARGET)

print("applied  :", applied)
print("skipped  :", skipped)
print("last pos :", target["last_pos"])
''',
"reconcile.py": '''import csv
import json

with open("data/tuesday.csv", encoding="utf-8", newline="") as f:
    source = {r["customer_id"]: r for r in csv.DictReader(f)}
with open("data/target.json", encoding="utf-8") as f:
    target = json.load(f)["rows"]

print("source rows :", len(source))
print("target rows :", len(target))
print("result      :", "MATCH" if source == target else "DIFFERENT")
''',
"load_customers.py": '''import csv
import json
import sys

with open(sys.argv[1], encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))

# a missing column turns into an empty value here
loaded = [{"customer_id": r["customer_id"], "phone": r.get("phone", "")}
          for r in rows]
with open("data/loaded.json", "w", encoding="utf-8", newline="\\n") as f:
    json.dump(loaded, f, indent=2)

print("loaded      :", len(loaded), "rows")
print("empty phone :", sum(1 for r in loaded if r["phone"] == ""), "rows")
''',
"detect_schema.py": '''import csv
import json
import sys
from datetime import datetime

SCHEMA = "data/expected_schema.json"


def is_integer(text):
    # 0100 is not a number to us: the leading zero would be lost
    digits = text.removeprefix("-")
    return digits.isascii() and digits.isdigit() and str(int(digits)) == digits


def is_timestamp(text):
    try:
        datetime.strptime(text, "%Y-%m-%d %H:%M:%S")
        return True
    except ValueError:
        return False


def guess_type(values):
    filled = [v for v in values if v]
    if not filled:
        return "unknown"
    if all(is_integer(v) for v in filled):
        return "integer"
    if all(is_timestamp(v) for v in filled):
        return "timestamp"
    return "text"


def type_fits(wanted, found):
    return wanted == "text" or found in (wanted, "unknown")


path = sys.argv[1]
with open(SCHEMA, encoding="utf-8") as f:
    schema = json.load(f)
expected = schema["columns"]
with open(path, encoding="utf-8", newline="") as f:
    reader = csv.DictReader(f)
    names = reader.fieldnames or []
    rows = list(reader)
actual = {c: guess_type([r[c] or "" for r in rows]) for c in names}

# compare what we expect with what arrived
@q10@added = [c for c in actual if c not in expected]
@q10@removed = [c for c in expected if c not in actual]
retyped = [c for c in expected if c in actual
           and not type_fits(expected[c]["type"], actual[c])]

# which changes stop the load?
@q11@breaking = bool(removed or retyped)

print("file     :", path)
print("expected : version", schema["version"])
print("added    :", ", ".join(added) or "none")
print("removed  :", ", ".join(removed) or "none")
print("retyped  :", ", ".join(retyped) or "none")

if breaking:
    print("decision : STOP")
    sys.exit(1)
if added and "--accept" in sys.argv:
    for c in added:
        kind = "text" if actual[c] == "unknown" else actual[c]
        expected[c] = {"type": kind, "nullable": True}
    schema["version"] += 1
    with open(SCHEMA, "w", encoding="utf-8", newline="\\n") as f:
        json.dump(schema, f, indent=2)
    print("decision : CONTINUE, saved as version", schema["version"])
elif added:
    print("decision : CONTINUE, review the new columns")
else:
    print("decision : CONTINUE")
''',
"task_one.py": '''"""Task one: soft delete.

rows  : dict, key -> row
event : dict with op, key, before, after

op c, u or r : store a copy of the after row, with is_deleted = False
op d         : keep the row, set its is_deleted to True
op d for a key that is not in rows : do nothing
Change rows in place. Do not change the event.
"""


def apply_event(rows, event):
    raise NotImplementedError("write task one here")
''',
"task_two.py": '''"""Task two: columns that must not be empty.

rows     : list of dicts, as csv.DictReader gives them
expected : dict, column -> {"type": ..., "nullable": True or False}

Return a sorted list of the columns that are not nullable
and still have an empty value in at least one row.
A value of spaces only counts as empty. A column that is missing
from the rows is not your job: the detector reports it as removed.
"""


def find_null_violations(rows, expected):
    raise NotImplementedError("write task two here")
''',
}


def render(text, filled=()):
    out = []
    for line in text.splitlines(keepends=True):
        if line.startswith("@"):
            _, page, line = line.split("@", 2)
            if page not in filled:
                continue
        out.append(line)
    return "".join(out)


def build(home=HOME, filled=()):
    def csv_text(lines, head=HEAD):
        return "\n".join([head, *lines]) + "\n"

    columns = {c: {"type": "text", "nullable": True} for c in HEAD.split(",")}
    columns["customer_id"] = {"type": "integer", "nullable": False}
    columns["updated_at"] = {"type": "timestamp", "nullable": False}
    emails = ["mona@example.com", "", "salma@example.com", "", "youssef@example.com"]
    blank = [TUESDAY[0], TUESDAY[1].replace("2,Karim", ",Karim"), *TUESDAY[2:]]
    target = {"last_pos": 1000, "rows": {r[0]: row(r) for r in MONDAY}}
    files = {
        "data/monday.csv": csv_text(MONDAY),
        "data/tuesday.csv": csv_text(TUESDAY),
        "data/change_log.jsonl": "".join(json.dumps(e) + "\n" for e in change_log()),
        "data/target.json": json.dumps(target, indent=2),
        "data/expected_schema.json": json.dumps(
            {"version": 1, "columns": columns}, indent=2),
        "incoming/day_ok.csv": csv_text(TUESDAY),
        "incoming/day_added.csv": csv_text(
            [f"{r},{e}" for r, e in zip(TUESDAY, emails)], HEAD + ",email"),
        "incoming/day_renamed.csv": csv_text(TUESDAY, HEAD.replace("phone", "mobile")),
        "incoming/day_retyped.csv": csv_text([f"C-{r}" for r in TUESDAY]),
        "incoming/day_nulls.csv": csv_text(blank),
    }
    files.update({name: render(text, filled) for name, text in SCRIPTS.items()})
    for name, text in files.items():
        path = home / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    (home / "data/loaded.json").unlink(missing_ok=True)
    return sorted(files)


if __name__ == "__main__":
    if HOME.exists() and "--reset" not in sys.argv:
        print("lecture-36 is already here. Nothing was changed.")
        print("To rebuild it and lose your edits: python start_lecture_36.py --reset")
        sys.exit(1)
    for name in build():
        print("wrote", name)
    print("ready:", HOME.as_posix())
