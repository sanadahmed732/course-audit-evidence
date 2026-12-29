# Makes the folder of lecture thirty-three: an inbox where files of four kinds arrive, the ready parts of a loader, and the task.
# It reads no folder of an earlier lecture, and it changes none. This lecture opens no database, so it does not need pg.env.
# Every file that you write in this lecture is made here, so your editor only has to open it and save it.
# All data is made up. There is no password in this file. Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

KEEP = r'''# Keeps the results: clean/, rejects/ and loads.csv. One file that arrives gives one file in clean/, so the same file again replaces its own result.
import csv
import json
from datetime import date
from pathlib import Path

CLEAN = Path("clean")
REJECTS = Path("rejects")
LOG = Path("loads.csv")
COLUMNS = ["file", "status", "read", "good", "rejected", "why", "arrived"]


def loaded():
    """The names of the files that we have loaded already. A refused file is not one of them, so it is tried again."""
    if not LOG.exists():
        return set()
    with open(LOG, encoding="utf-8", newline="") as file:
        return {row["file"] for row in csv.DictReader(file) if row["status"] == "loaded"}


def save_clean(path, rows):
    """One JSON object in each line. The file gets its name only when it is complete."""
    CLEAN.mkdir(exist_ok=True)
    part = CLEAN / f"{path.stem}.part"
    part.write_text("".join(json.dumps(row, default=str) + "\n" for row in rows), encoding="ascii", newline="\n")
    part.replace(CLEAN / f"{path.stem}.jsonl")


def save_rejects(path, bad):
    """bad is a list of [line, reason, row]. The row goes in as it came."""
    file = REJECTS / f"{path.stem}.csv"
    if not bad:
        file.unlink(missing_ok=True)
        return
    REJECTS.mkdir(exist_ok=True)
    with open(file, "w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["file", "line", "reason", "raw"])
        for line, reason, row in bad:
            writer.writerow([path.name, line, reason, json.dumps(row, default=str)])


def one_line(path, status, read, good, rejected, why):
    arrived = date.fromtimestamp(path.stat().st_mtime).isoformat()
    first = not LOG.exists()
    with open(LOG, "a", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        if first:
            writer.writerow(COLUMNS)
        writer.writerow([path.name, status, read, good, rejected, why, arrived])
    print(f"{status:<9} {path.name:<31} read {read:>3}  good {good:>3}  rejected {rejected:>2}  {why}".rstrip())


def write_log(path, rows, bad=()):
    """The last thing to write about a file: until this line is there, the file counts as new."""
    one_line(path, "loaded", len(rows), len(rows) - len(bad), len(bad), "")


def refuse(path, read, why):
    """Nothing of this file goes in. It stays new, so it is tried again when a better one comes."""
    one_line(path, "refused", read, 0, 0, why)
'''

ARRIVE = r'''# Plays the four sources: it puts the files of one day in inbox/, as they would arrive: python arrive.py 14
#   python arrive.py 14 stock     the stock counts of that day, in stockbox/, for your task
# All data is made up. No real company gives you such a button.
import csv
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

with open("products.csv", encoding="utf-8", newline="") as file:
    PRODUCTS = [row["product"] for row in csv.DictReader(file)]
SIZE = {"tanta": 40, "alex": 36, "cairo": 30, "online": 52}
FIELDS = ["sale_id", "sold_at", "product", "quantity", "amount"]


def sales(source, day):
    start = {"tanta": 1, "alex": 2, "cairo": 3, "online": 4}[source] * 100000 + day * 1000
    rows = []
    for n in range(1, SIZE[source] + 1):
        sold = datetime(2026, 12, day, 10) + timedelta(minutes=n * 780 // (SIZE[source] + 1))
        quantity = 1 + (n * 7 + day) % 4
        rows.append({"sale_id": start + n, "sold_at": str(sold), "product": PRODUCTS[(n * 5 + day) % len(PRODUCTS)], "quantity": quantity, "amount": quantity * (18.5 + n * 11 % 60)})
    return rows


def put(folder, name, data, day, hour=23):
    """Write the bytes, and give the file the time at which it arrived."""
    path = Path(folder) / name
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(data)
    moment = datetime(2026, 12, day, hour, 10).timestamp()
    os.utime(path, (moment, moment))
    print(f"arrived   {name}")


def as_csv(rows, encoding, delimiter=","):
    lines = [delimiter.join(rows[0])] + [delimiter.join(f"{value:.2f}" if isinstance(value, float) else str(value) for value in row.values()) for row in rows]
    return ("\r\n".join(lines) + "\r\n").encode(encoding)


def as_jsonl(rows):
    return "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows).encode("utf-8")


def as_json(rows):
    return json.dumps({"source": "alex", "rows": rows}, ensure_ascii=False, indent=1).encode("utf-8")


def as_parquet(rows):
    import pyarrow
    from pyarrow import parquet
    sink = pyarrow.BufferOutputStream()
    parquet.write_table(pyarrow.Table.from_pylist([row | {"sold_at": datetime.fromisoformat(row["sold_at"])} for row in rows]), sink)
    return sink.getvalue().to_pybytes()


def send_sales(day):
    tanta, alex, cairo, online = (sales(source, day) for source in SIZE)
    name = f"2026-12-{day}"
    if day == 16:
        # A normal bad day: some lines are wrong, one file lost a column, and one file of yesterday comes only now.
        tanta[6]["quantity"] = "two"
        tanta[11]["amount"] = -45.0
        tanta[17]["sale_id"] = ""
        tanta[23]["sold_at"] = "2026-12-06 17:20:00"
        tanta[30]["product"] = "???"
        cairo[8]["quantity"] = 0
        alex = [{("total" if key == "amount" else key): value for key, value in row.items()} for row in alex]
        put("inbox", "sales_cairo_2026-12-15.jsonl", as_jsonl(sales("cairo", 15)), 16, 9)
        Path("inbox/sales_cairo_2026-12-15.jsonl.part").unlink(missing_ok=True)
    if day == 17:
        put("inbox", "sales_alex_2026-12-16.json", as_json(sales("alex", 16)), 17, 11)
    put("inbox", f"sales_alex_{name}.json", as_json(alex), day)
    data = as_jsonl(cairo)
    if day == 15:
        put("inbox", f"sales_cairo_{name}.jsonl.part", data[:len(data) * 2 // 5], day)
    elif day == 16:
        lines = data.split(b"\n")
        lines[20] = lines[20][:41]
        put("inbox", f"sales_cairo_{name}.jsonl", b"\n".join(lines), day)
    else:
        put("inbox", f"sales_cairo_{name}.jsonl", data, day)
    put("inbox", f"sales_online_{name}.parquet", as_parquet(online), day)
    put("inbox", f"sales_tanta_{name}.csv", as_csv(tanta, "cp1256"), day)
    if day == 15:
        put("inbox", "sales_tanta_15-12-2026.csv", as_csv(tanta, "cp1256"), day)
        put("inbox", "sales alex final.xlsx", b"PK made up, and not a real workbook", day)


def stock(branch, day):
    shelves = ("A1", "A2", "B1; left", "B2")
    base = {"tanta": 100, "alex": 200, "cairo": 300}[branch]
    return [{"item_id": base + n, "counted_at": f"2026-12-{day} 21:{n:02}:00", "pieces": (n * 13 + day) % 40, "shelf": shelves[n % 4]} for n in range(1, 25)]


def as_excel_csv(rows):
    """As Excel saves it here: a hidden mark at the start, and ; between the columns."""
    lines = [";".join(rows[0])] + [";".join(f'"{value}"' if ";" in str(value) else str(value) for value in row.values()) for row in rows]
    return ("\r\n".join(lines) + "\r\n").encode("utf-8-sig")


def send_stock(day):
    tanta, alex, cairo = (stock(branch, day) for branch in ("tanta", "alex", "cairo"))
    if day == 16:
        tanta[4]["pieces"] = "many"
        tanta[9]["item_id"] = ""
        alex[2]["pieces"] = -3
        cairo = [{("count" if key == "pieces" else key): value for key, value in row.items()} for row in cairo]
        put("stockbox", "stock_alex_20261215.jsonl", as_jsonl(stock("alex", 15)), 16, 9)
        Path("stockbox/stock_alex_20261215.jsonl.part").unlink(missing_ok=True)
    if day == 17:
        put("stockbox", "stock_cairo_20261216.csv", as_excel_csv(stock("cairo", 16)), 17, 11)
    put("stockbox", f"stock_tanta_202612{day}.csv", as_excel_csv(tanta), day)
    put("stockbox", f"stock_cairo_202612{day}.csv", as_excel_csv(cairo), day)
    data = as_jsonl(alex)
    if day == 15:
        put("stockbox", f"stock_alex_202612{day}.jsonl.part", b"\n".join(data.split(b"\n")[:9]) + b"\n", day)
        put("stockbox", "stock notes.txt", b"call tanta about shelf B2", day)
    else:
        put("stockbox", f"stock_alex_202612{day}.jsonl", data, day)


if len(sys.argv) not in (2, 3) or sys.argv[1] not in ("14", "15", "16", "17") or sys.argv[2:] not in ([], ["stock"]):
    sys.exit("STOPPED  type a day from 14 to 17, and stock after it if you want the stock counts")
(send_stock if sys.argv[2:] else send_sales)(int(sys.argv[1]))
'''

PEEK = """# Shows the first lines of a file as they are on the disk, before anybody reads them as letters: python peek.py tanta 14
#   python peek.py tanta 16 8      only line 8
import sys
from pathlib import Path

source, day, *line = sys.argv[1:]
wanted = [int(line[0])] if line else [1, 2]
path = next(path for path in Path("inbox").glob(f"sales_{source}_2026-12-{day}.*") if path.suffix != ".part")
with open(path, "rb") as file:
    for number, text in enumerate(file, 1):
        if number in wanted:
            print(number, text[:60])
"""

GUESS = """# Reads the .csv file of one day with three encodings, and asks each time: how many products do we know? python guess.py tanta 14
import csv
import sys

with open("products.csv", encoding="utf-8", newline="") as file:
    products = {row["product"] for row in csv.DictReader(file)}
for encoding in ("utf-8", "cp1252", "cp1256"):
    try:
        with open(f"inbox/sales_{sys.argv[1]}_2026-12-{sys.argv[2]}.csv", encoding=encoding, newline="") as file:
            rows = list(csv.DictReader(file))
        print(f"{encoding:<7} no error, and we know {sum(row['product'] in products for row in rows)} of {len(rows)} products")
    except UnicodeDecodeError as error:
        print(f"{encoding:<7} STOPPED: {error.reason} at byte {error.start}")
"""

READERS = '''# One reader for each kind of file. Each one gives the same thing: a list of rows, and each row is a dict.
import csv
import json

from pyarrow.parquet import read_table

with open("sources.csv", encoding="utf-8", newline="") as file:
    ENCODING = {row["source"]: row["encoding"] for row in csv.DictReader(file)}


def read_csv(path):
    with open(path, encoding=ENCODING[path.stem.split("_")[1]], newline="") as file:
        return list(csv.DictReader(file))


def read_json(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)["rows"]


def one_line(line):
    """A line that is not JSON does not stop the others. It goes on as a broken row."""
    try:
        return json.loads(line)
    except ValueError:
        return {"broken": line.strip()}


def read_jsonl(path):
    with open(path, encoding="utf-8") as file:
        return [one_line(line) for line in file]


def read_parquet(path):


READERS = {".csv": read_csv, ".json": read_json, ".jsonl": read_jsonl, ".parquet": read_parquet}
'''

SHAPES = """# Reads one file of each kind, and shows what one amount and one time look like after it.
from pathlib import Path

from readers import READERS

for name in ("tanta_2026-12-14.csv", "alex_2026-12-14.json", "cairo_2026-12-14.jsonl", "online_2026-12-14.parquet"):
    path = Path("inbox") / f"sales_{name}"
    rows = READERS[path.suffix](path)
    amount, sold = rows[0]["amount"], rows[0]["sold_at"]
    print(f"{path.suffix:<9} {len(rows)} rows   amount: {type(amount).__name__:<6} {amount!r:<8} sold_at: {type(sold).__name__}")
"""

FIND = '''# Which files in inbox/ are ours, and which of them are new? The name says it, and loads.csv remembers it: python find.py
import csv
from datetime import date
from pathlib import Path

from keep import loaded

INBOX = Path("inbox")
with open("sources.csv", encoding="utf-8", newline="") as file:
    ENDING = {row["source"]: row["ending"] for row in csv.DictReader(file)}


def is_day(text):
    try:
        return date.fromisoformat(text).isoformat() == text
    except ValueError:
        return False


def ours(path):
    """sales, then the source, then the day, and the ending that this source agreed on."""
    parts = path.stem.split("_")
    if len(parts) != 3 or parts[0] != "sales" or not is_day(parts[2]):
        return False
    agreed = ENDING.get(parts[1])


def new_files():
    done = []
    found = []
    for path in sorted(INBOX.iterdir()):
        if not ours(path):
            print(f"ignored   {path.name}")
            continue
        if path.name in done:
            continue
        print(f"new       {path.name}")
        found.append(path)
    return found


if __name__ == "__main__":
    new_files()
'''

LOAD = """# Loads every new file of inbox/ as it is: python load.py
from find import new_files
from keep import save_clean, write_log
from readers import READERS

for path in new_files():
    rows = READERS[path.suffix](path)
"""

CHECK = """# The agreement about one sale. check() gives the clean row and no reason, or no row and the reason.
import csv

NEEDED = ("sale_id", "sold_at", "product", "quantity", "amount")
with open("products.csv", encoding="utf-8", newline="") as file:
    PRODUCTS = {row["product"] for row in csv.DictReader(file)}


def check(row, day):
    if "broken" in row:
        return None, "the line is not JSON"
    for name in NEEDED:
        if row.get(name) in (None, ""):
            return None, f"{name} is empty"
    sold = str(row["sold_at"])
    try:
        number = int(row["sale_id"])
        quantity = int(row["quantity"])
    except ValueError:
        return None, "a number cannot be read"
    if row["product"] not in PRODUCTS:
        return None, "we do not know the product"
    if quantity < 1 or not amount > 0:
        return None, "quantity and amount have to be above zero"
    return {"sale_id": number, "sold_at": sold, "product": row["product"], "quantity": quantity, "amount": amount}, None
"""

NIGHTLY = """# Loads every new file of inbox/, and checks each line before it keeps it: python nightly.py
from check import NEEDED, check
from find import new_files
from keep import refuse, save_clean, save_rejects, write_log
from readers import READERS

for path in new_files():
    try:
        rows = READERS[path.suffix](path)
    except ValueError:
        refuse(path, 0, "nobody can read it")
        continue
    lost = [name for name in NEEDED if not any(name in row for row in rows)]
    if lost:
        refuse(path, len(rows), "no column " + " ".join(lost))
        continue
    good, bad = [], []
    for line, row in enumerate(rows, 2 if path.suffix == ".csv" else 1):
        clean, why = check(row, path.stem.split("_")[2])
        if clean:
            good.append(clean)
        else:
    save_clean(path, good)
    write_log(path, rows, bad)
"""

TRY = """# Six sales, and one question for each: is it clean, and if not, why?
from check import PRODUCTS, check

good = {"sale_id": "116001", "sold_at": "2026-12-16 10:19:00", "product": min(PRODUCTS), "quantity": "2", "amount": "45.50"}
for change in ({}, {"quantity": "two"}, {"amount": ""}, {"amount": "-45.50"}, {"sold_at": "2026-12-06 10:19:00"}, {"product": "???"}):
    row, reason = check(good | change, "2026-12-16")
    print(f"{str(change or 'nothing wrong'):<40} {'clean, amount ' + repr(row['amount']) if row else 'REJECTED: ' + reason}")
"""

TOTAL = """# Adds up everything in clean/, one line for each source.
import json
import sys
from pathlib import Path

totals = {}
for file in sorted(Path("clean").glob("sales_*.jsonl")):
    source = file.stem.split("_")[1]
    for line in file.read_text(encoding="ascii").splitlines():
        amount = json.loads(line)["amount"]
        if isinstance(amount, str):
            sys.exit(f"STOPPED  {file.name}: amount is the text {amount!r}, and nobody can add up a text")
        count, money = totals.get(source, (0, 0))
        totals[source] = count + 1, money + amount
for source, (count, money) in totals.items():
    print(f"{source:<8} {count:>4} sales  {money:>10.2f} pounds")
"""

LATE = """# Each source owes us one file for each day. Which ones came, which ones came late, and which ones are still missing?
import csv
import sys
from datetime import date, timedelta

with open("sources.csv", encoding="utf-8", newline="") as file:
    sources = [row["source"] for row in csv.DictReader(file)]
state, days = {}, set()
with open("loads.csv", encoding="utf-8", newline="") as file:
    for row in csv.DictReader(file):
        kind, source, day = row["file"].partition(".")[0].split("_")
        if kind == "sales":
            late = (date.fromisoformat(row["arrived"]) - date.fromisoformat(day)).days
            state[source, day] = "refused" if row["status"] == "refused" else f"late by {late}" if late else "on time"
            days.add(day)
if not days:
    sys.exit("STOPPED  there is no sales file in loads.csv yet")
day, days = min(days), sorted(days)
every = []
while day <= days[-1]:
    every.append(day)
    day = (date.fromisoformat(day) + timedelta(days=1)).isoformat()
print(f"{'':<8} " + " ".join(f"{day:<11}" for day in every).rstrip())
for source in sources:
    print(f"{source:<8} " + " ".join(f"{state.get((source, day), 'MISSING'):<11}" for day in every).rstrip())
waiting = [f"{source} {day}" for source in sources for day in every if state.get((source, day), "refused") == "refused"]
print("we still wait for: " + (", ".join(waiting) or "nobody"))
"""

SOURCES = """source,ending,encoding
tanta,.csv,cp1256
alex,.json,utf-8
cairo,.jsonl,utf-8
online,.parquet,none
"""

STOCK = """# Loads every new stock count of stockbox/: python stock.py
import csv
import json
from pathlib import Path

from keep import loaded, refuse, save_clean, save_rejects, write_log

BOX = Path("stockbox")
"""

TASK = """# Shop inbox: the task

Before anything else, in shop-inbox, with the internet on. It brings one library, pyarrow, and it can take some minutes:
  git init -b main
  python -m venv .venv
  source .venv/Scripts/activate
  python -m pip install -r needs.txt

The branches count their stock each evening, and send one file each. You load the counts, and you say what you did not load, and why.

What we know
- The files arrive in stockbox/. To get them: python arrive.py 14 stock, and then 15, 16 and 17, one after the other.
- A name looks like this: stock_tanta_20261214.csv or stock_alex_20261214.jsonl. Anything else in stockbox/ is not for you.
- A file that ends in .part is still arriving. Leave it alone: tomorrow it has its real name.
- .csv comes from Excel: utf-8 with the hidden mark at the start (utf-8-sig), and ; between the columns.
- .jsonl is utf-8, with one JSON object in each line.
- The columns: item_id, counted_at, pieces and shelf.

Your file is here already: stock.py. Open it, write in it and save it. You make no new file.
Run it with: python stock.py
readers.py, find.py, load.py, check.py and nightly.py do the same work for the sales. Read them, and take from them what you need.

Part one: stock.py
- Find the files of stockbox/ that are ours, and that are not loaded yet: loaded() of keep.py gives the names of the old ones.
- Read them all, and save the rows of each file as they came: save_clean(path, rows)
- Then write one line about each file: write_log(path, rows)
- Run it twice. The second time there is nothing to do.
- Commit everything in Git. Then ask the checker: python ../check_inbox.py 1

Part two: stock.py
- A line is good when all of this is true: no column is empty, item_id and pieces are whole numbers, pieces is 0 or more,
  and counted_at is on the day that is in the name of the file.
- A good row goes to clean with item_id and pieces as numbers.
- A bad line goes to save_rejects(path, bad). bad is a list of [line, reason, row].
  line is the number of the line in the file. In .csv the names of the columns are line 1, so the first row is line 2. In .jsonl it is line 1.
  A line that is not JSON is a bad line too. The other lines of that file are still good.
- Then write_log(path, rows, bad), where rows is everything that you read from the file, the bad lines too.
- A file with no such column at all, or a file that cannot be read, is refused: refuse(path, READ, "why"). READ is how many rows you read, or 0.
  Nothing of it goes to clean, and the other files go on.
- A file can come late, on any later day. Load it when it comes.
- Commit everything in Git. Then ask the checker: python ../check_inbox.py 2
"""

# The names of the products are Arabic. They are written here as numbers of letters, so that this file stays ASCII.
PRODUCTS = ("\u0633\u0643\u0631", "\u0623\u0631\u0632", "\u0634\u0627\u064a", "\u0632\u064a\u062a", "\u0645\u0643\u0631\u0648\u0646\u0629", "\u0639\u062f\u0633", "\u062f\u0642\u064a\u0642", "\u0645\u0644\u062d", "\u062c\u0628\u0646\u0629", "\u0644\u0628\u0646", "\u0635\u0627\u0628\u0648\u0646", "\u0628\u0646")

if (HERE / "shop-inbox").exists():
    print("STOPPED: shop-inbox is already here. Nothing was changed.")
    sys.exit(1)

project = {"keep.py": KEEP, "arrive.py": ARRIVE, "peek.py": PEEK, "guess.py": GUESS, "readers.py": READERS, "shapes.py": SHAPES, "find.py": FIND, "load.py": LOAD, "check.py": CHECK, "nightly.py": NIGHTLY, "try_check.py": TRY,
           "total.py": TOTAL, "late.py": LATE, "sources.csv": SOURCES, "products.csv": "product\n" + "".join(word + "\n" for word in PRODUCTS), "stock.py": STOCK, "TASK.md": TASK,
           "needs.txt": "pyarrow>=22,<30\n", ".gitignore": ".venv/\n__pycache__/\ninbox/\nstockbox/\nclean/\nrejects/\nloads.csv\n"}

for folder in ("", "inbox", "stockbox"):
    (HERE / "shop-inbox" / folder).mkdir()
for name, text in project.items():
    (HERE / "shop-inbox" / name).write_text(text, encoding="utf-8", newline="\n")

print("Made  : shop-inbox")
print("Data  : made up")
