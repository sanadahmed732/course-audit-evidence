# Checks the loader of lecture thirty-three. Run it from inside shop-inbox:
#   python ../check_inbox.py 1
#   python ../check_inbox.py 2
# It makes a new folder with a stockbox of its own, puts files of its own in it, and runs YOUR stock.py there, night after night.
# It removes that folder at the end. It never touches your stockbox, your clean, your rejects or your loads.csv.
# Screen output is ASCII only.
import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

not_ready = []
SHELVES = ("C1", "C2; right", "\u0631\u0641 3", "D1")


class Problem(Exception):
    pass


def rows_of(branch, day, size=9):
    base = {"north": 700, "south": 800, "west": 900}[branch]
    return [{"item_id": base + n, "counted_at": f"2031-01-{day:02} 20:{n:02}:00", "pieces": (n * 7 + day) % 30, "shelf": SHELVES[n % 4]} for n in range(1, size + 1)]


def as_csv(rows):
    lines = [";".join(rows[0])] + [";".join(f'"{value}"' if ";" in str(value) else str(value) for value in row.values()) for row in rows]
    return ("\r\n".join(lines) + "\r\n").encode("utf-8-sig")


def as_jsonl(rows):
    return "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows).encode("utf-8")


def show(name, problems):
    print(f"{'WRONG' if problems else 'OK':<8} {name}", flush=True)
    for line in problems:
        print("         " + str(line).encode("ascii", "backslashreplace").decode()[:140], flush=True)
    if problems:
        not_ready.append(name)


def finish():
    if not_ready:
        print("NOT READY: " + ", ".join(not_ready))
        sys.exit(1)
    print("READY")
    sys.exit()


class House:
    """A new folder with a copy of the learner's programs, and a stockbox of the checker."""

    def __init__(self):
        for name in ("stock.py", "keep.py"):
            if not Path(name).exists():
                raise Problem(f"There is no {name} here")
        self.place = Path(tempfile.mkdtemp(prefix="check_inbox_"))
        for file in Path(".").iterdir():
            if file.is_file() and file.suffix in (".py", ".csv", ".json") and file.name != "loads.csv":
                shutil.copy(file, self.place / file.name)
        (self.place / "stockbox").mkdir()

    def put(self, name, data, day):
        path = self.place / "stockbox" / name
        path.write_bytes(data)
        moment = datetime(2031, 1, day, 23, 5).timestamp()
        os.utime(path, (moment, moment))

    def run(self):
        env = os.environ | {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"}
        before = len(self.log())
        try:
            done = subprocess.run([sys.executable, "stock.py"], cwd=self.place, env=env, capture_output=True, encoding="utf-8", errors="replace", timeout=60)
        except subprocess.TimeoutExpired:
            raise Problem("It was still running after 60 seconds")
        if done.returncode:
            lines = [line.strip() for line in (done.stdout + done.stderr).splitlines() if line.strip()] or ["(nothing on the screen)"]
            raise Problem("It stopped: " + re.sub(r"([A-Za-z]:[\\/]|/(tmp|var|home)/)[^'\"]*", "(a folder)", lines[-1]))
        return self.log()[before:]

    def log(self):
        file = self.place / "loads.csv"
        if not file.exists():
            return []
        with open(file, encoding="utf-8", newline="") as text:
            return list(csv.DictReader(text))

    def clean(self, name):
        file = self.place / "clean" / (name.partition(".")[0] + ".jsonl")
        if not file.exists():
            return None
        return [json.loads(line) for line in file.read_text(encoding="utf-8").splitlines()]

    def rejects(self, name):
        file = self.place / "rejects" / (name.partition(".")[0] + ".csv")
        if not file.exists():
            return []
        with open(file, encoding="utf-8", newline="") as text:
            return list(csv.DictReader(text))


def same_files(lines, wanted):
    """The files of this night in loads.csv: each one once, and no other."""
    names = [line["file"] for line in lines]
    for name in names:
        if name.endswith(".part"):
            raise Problem(f"{name} was still arriving, and you loaded the first part of it")
        if name not in wanted:
            raise Problem(f"{name}: nobody asked for it tonight")
    for name in wanted:
        if names.count(name) != 1:
            raise Problem(f"{name}: Expected 1 line in loads.csv tonight. Found {names.count(name)}")


def counts(lines, name, status, read, good, rejected):
    line = next(line for line in lines if line["file"] == name)
    if line["status"] != status:
        raise Problem(f"{name}: Expected {status}. Found {line['status']}")
    found = (line["read"], line["good"], line["rejected"])
    if read is not None and found != (str(read), str(good), str(rejected)):
        raise Problem(f"{name}: Expected read {read}, good {good}, rejected {rejected}. Found read {found[0]}, good {found[1]}, rejected {found[2]}")
    if status == "refused" and len(line["why"].split()) < 2:
        raise Problem(f"{name}: it is refused, and why does not say the reason")


def same_rows(house, name, wanted):
    found = house.clean(name)
    if found is None:
        raise Problem(f"{name}: there is no clean/{name.partition('.')[0]}.jsonl")
    if len(found) != len(wanted):
        raise Problem(f"{name}: Expected {len(wanted)} rows in clean. Found {len(found)}")
    for row, right in zip(found, wanted):
        if not isinstance(row, dict) or set(row) != set(right):
            raise Problem(f"{name}: Expected the columns {', '.join(right)}. Found {', '.join(ascii(key)[1:-1] for key in row)}")
        for key in right:
            if row[key] != right[key] or type(row[key]) is not type(right[key]):
                raise Problem(f"{name}, item {right['item_id']}: {key}: Expected {ascii(right[key])}. Found {ascii(row[key])}")


def text_rows(rows):
    return [{key: str(value) for key, value in row.items()} for row in rows]


def part_one(house):
    title = "Night 1, two branches, and a third one that is still sending"
    try:
        north, south, west = rows_of("north", 5), rows_of("south", 5), rows_of("west", 5)
        house.put("stock_north_20310105.csv", as_csv(north), 5)
        house.put("stock_south_20310105.jsonl", as_jsonl(south), 5)
        house.put("stock_west_20310105.jsonl.part", as_jsonl(west[:4]), 5)
        house.put("stock notes.txt", b"call the north branch", 5)
        house.put("~$stock_north_20310105.xlsx", b"PK", 5)
        lines = house.run()
        same_files(lines, ("stock_north_20310105.csv", "stock_south_20310105.jsonl"))
        for name in ("stock_north_20310105.csv", "stock_south_20310105.jsonl"):
            counts(lines, name, "loaded", 9, 9, 0)
        same_rows(house, "stock_south_20310105.jsonl", south)
        same_rows(house, "stock_north_20310105.csv", text_rows(north))
        title = "The same night again"
        if house.run():
            raise Problem("Nothing new came, and it loaded something again")
        title = "Night 2, the third branch has finished"
        (house.place / "stockbox" / "stock_west_20310105.jsonl.part").unlink()
        house.put("stock_west_20310105.jsonl", as_jsonl(west), 6)
        house.put("stock_north_20310106.csv", as_csv(rows_of("north", 6)), 6)
        lines = house.run()
        same_files(lines, ("stock_west_20310105.jsonl", "stock_north_20310106.csv"))
        same_rows(house, "stock_west_20310105.jsonl", west)
        same_rows(house, "stock_north_20310106.csv", text_rows(rows_of("north", 6)))
    except Problem as problem:
        raise Problem(f"{title}\n{problem}")


def same_rejects(house, name, wanted):
    found = house.rejects(name)
    lines = sorted(row["line"] for row in found)
    if lines != sorted(str(line) for line in wanted):
        raise Problem(f"{name}: Expected the lines {', '.join(map(str, wanted))} in rejects. Found {', '.join(lines) or 'nothing'}")
    for row in found:
        if len(row["reason"].split()) < 2:
            raise Problem(f"{name}, line {row['line']}: there is no reason")
        if wanted[int(row["line"])] not in row["raw"]:
            raise Problem(f"{name}, line {row['line']}: raw does not hold the line that came")


def part_two(house):
    title = "Night 1, and every line is good"
    try:
        north, south = rows_of("north", 5), rows_of("south", 5)
        south[4]["pieces"] = 0
        house.put("stock_north_20310105.csv", as_csv(north), 5)
        house.put("stock_south_20310105.jsonl", as_jsonl(south), 5)
        lines = house.run()
        names = ("stock_north_20310105.csv", "stock_south_20310105.jsonl")
        same_files(lines, names)
        for name, rows in zip(names, (north, south)):
            counts(lines, name, "loaded", 9, 9, 0)
            same_rows(house, name, rows)
        title = "Night 2, and some lines are bad"
        north, south = rows_of("north", 6), rows_of("south", 6)
        good_north, good_south = [dict(row) for number, row in enumerate(north, 2) if number not in (3, 6, 9)], [dict(row) for number, row in enumerate(south, 1) if number not in (2, 5, 7)]
        north[1]["pieces"], north[4]["item_id"], north[7]["counted_at"] = "a few", "", "2031-01-04 20:08:00"
        south[1]["pieces"], south[4]["shelf"] = -6, None
        broken = as_jsonl(south).split(b"\n")
        broken[6] = broken[6][:30]
        house.put("stock_north_20310106.csv", as_csv(north), 6)
        house.put("stock_south_20310106.jsonl", b"\n".join(broken), 6)
        lines = house.run()
        names = ("stock_north_20310106.csv", "stock_south_20310106.jsonl")
        same_files(lines, names)
        for name, rows, bad in zip(names, (good_north, good_south), ({3: "a few", 6: "20:05", 9: "2031-01-04"}, {2: "-6", 5: "805", 7: "807"})):
            same_rejects(house, name, bad)
            counts(lines, name, "loaded", 9, 6, 3)
            same_rows(house, name, rows)
        title = "Night 3, one file lost a column, and nobody can read another one"
        north, south, west = rows_of("north", 7), rows_of("south", 7), rows_of("west", 7)
        house.put("stock_north_20310107.csv", as_csv([{("count" if key == "pieces" else key): value for key, value in row.items()} for row in north]), 7)
        house.put("stock_south_20310107.jsonl", as_jsonl(south).decode("utf-8").encode("utf-16"), 7)
        house.put("stock_west_20310107.jsonl", as_jsonl(west), 7)
        lines = house.run()
        names = ("stock_north_20310107.csv", "stock_south_20310107.jsonl", "stock_west_20310107.jsonl")
        same_files(lines, names)
        for name in names[:2]:
            counts(lines, name, "refused", None, 0, 0)
            if house.clean(name) is not None:
                raise Problem(f"{name}: it is refused, and still it is in clean")
        counts(lines, names[2], "loaded", 9, 9, 0)
        same_rows(house, names[2], west)
        title = "Night 4, a file of 5 January comes only now, and the two bad files come again"
        house.put("stock_west_20310105.jsonl", as_jsonl(rows_of("west", 5)), 8)
        house.put(names[0], as_csv(north), 8)
        house.put(names[1], as_jsonl(south), 8)
        house.put("stock_north_20310108.csv", as_csv(rows_of("north", 8)), 8)
        lines = house.run()
        came = {line["file"] for line in lines}
        if "stock_west_20310105.jsonl" not in came and "stock_north_20310108.csv" in came:
            raise Problem("stock_west_20310105.jsonl came late, and you never loaded it\nloads.csv says what is new. The day in the name does not")
        same_files(lines, ("stock_west_20310105.jsonl", names[0], names[1], "stock_north_20310108.csv"))
        for name, rows in (("stock_west_20310105.jsonl", rows_of("west", 5)), (names[0], north), (names[1], south)):
            counts(lines, name, "loaded", 9, 9, 0)
            same_rows(house, name, rows)
        title = "Night 5, and nothing is new"
        if house.run():
            raise Problem("Nothing new came, and it loaded something again")
    except Problem as problem:
        raise Problem(f"{title}\n{problem}")


def play(what):
    house = None
    try:
        house = House()
        what(house)
        return []
    except Problem as problem:
        return str(problem).splitlines()
    finally:
        if house:
            shutil.rmtree(house.place, ignore_errors=True)


def saved():
    if not Path(".git").exists():
        return ["There is no Git repository here"]
    done = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], capture_output=True, encoding="utf-8", errors="replace")
    names = [one[3:].strip('"') for one in done.stdout.splitlines()]
    return ["Not committed : " + ", ".join(names[:6])] if names else []


reader = argparse.ArgumentParser(prog="check_inbox.py", description="Check the loader of lecture thirty-three")
reader.add_argument("part", type=int, choices=(1, 2), help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("sources.csv").exists():
    print("NOT READY: this is not shop-inbox. Check pwd.")
    sys.exit(1)
show("stock.py", play(part_one if part == 1 else part_two))
show("Git", saved())
finish()
