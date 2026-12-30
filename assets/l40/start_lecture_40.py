"""Lecture 40 start script. Run it ONCE, OFF CAMERA, before page p01.

    python start_lecture_40.py

Run it in /c/de-course. Creates the source tree of the lecture in the folder
lecture-40: code only, no data files. Both parts of the lecture work in this
one folder, so it is never run again between them.

The lecture needs one library. Install it once, off camera, in the virtual
environment of the course:

    python -m pip install -r lecture-40/requirements.txt

It refuses to touch an existing folder. --reset deletes the whole folder and
starts again from page p01. ASCII output only.
"""
import argparse
import shutil
import sys
from pathlib import Path

FOLDER = "lecture-40"
FILES = {}

FILES['requirements.txt'] = r'''pyarrow==27.0.0
'''

FILES['columns.py'] = r'''"""Part one: six small steps from rows of text to typed columns."""
from itertools import groupby

import pyarrow as pa
import pyarrow.parquet as pq

ROW_GROUP = 20_000  # small on purpose, so that the lesson has ten groups


def to_columns(rows):
    """Turn a list of row dictionaries into {column name: list of values}."""
    columns = None
    # one list for every column name
    return columns


def dictionary_encode(values):
    """Return (distinct values, one small number for every value)."""
    distinct = codes = None
    # keep every text once, and write its position instead
    return distinct, codes


def run_lengths(values):
    """Return [(value, how many times in a row), ...]."""
    runs = None
    # count neighbours that are equal
    return runs


def write_parquet(rows, schema, path):
    """Write the rows to one Parquet file, with the agreed types."""
    # typed table first, then compressed column chunks


def read_columns(path, names):
    """Read only the named columns of a Parquet file."""
    table = None
    # ask for the names, not for the whole file
    return table


def lost_types(expected, actual):
    """Return the names of the columns whose type is not the agreed one."""
    lost = None
    # compare the types name by name
    return lost
'''

FILES['layout.py'] = r'''"""Part two: six steps that decide how much of a table must be read."""
import pyarrow as pa
import pyarrow.parquet as pq

from columns import ROW_GROUP

SMALL = 1_000_000  # bytes. Real tables use a much larger limit


def value_ranges(meta, column):
    """Return [(smallest, largest)] of one column, for every row group."""
    ranges = None
    # the footer already knows, no data is read
    return ranges


def groups_to_read(ranges, wanted):
    """Return the numbers of the row groups that may hold the value."""
    keep = None
    # skip a group when the value is outside its range
    return keep


def write_sorted(table, column, path):
    """Write the table again, ordered by one column."""
    # equal values become neighbours


def write_partitions(table, column, root):
    """Write one folder per value. A second run replaces, never doubles."""
    # the folder name carries the value


def read_together(files):
    """Read old and new files as one table, even when a column was added."""
    table = None
    # a column that an old file does not have becomes null there
    return table


def small_files(files):
    """Return the files that are too small to live alone."""
    small = None
    # look at the size on disk
    return small
'''

FILES['shop.py'] = r'''"""The practice orders, the agreed schema, and small printing helpers."""
import csv
import json
import random
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import pyarrow as pa

DATA = Path("data")
LAKE = Path("lake")
ROWS = 200_000
SCHEMA = pa.schema([
    ("order_id", pa.string()), ("order_date", pa.date32()),
    ("customer_code", pa.string()), ("city", pa.string()),
    ("status", pa.string()), ("quantity", pa.int64()),
    ("amount", pa.decimal128(10, 2)), ("comment", pa.string())])
CITIES = ["Cairo", "Alexandria", "Tanta", "Zifta",
          "Mansoura", "Aswan", "Luxor", "Suez"]
STATUSES = ["paid", "shipped", "new", "paid", "cancelled"]
PRICES = ["45.50", "120.00", "89.75", "15.25", "230.00", "64.99"]


class NotBuilt(Exception):
    """A function of the lesson still has no answer in it."""


def make_order(n, day):
    """One order. The same n and day always give the same order."""
    pick = random.Random(n).random  # fixed by n: same data on every computer
    quantity = int(pick() * 5) + 1
    return {"order_id": f"O-{n:06}", "order_date": day,
            "customer_code": f"{int(pick() * 9000) + 100:04}",
            "city": CITIES[int(pick() * 8)],
            "status": STATUSES[int(pick() * 5)], "quantity": quantity,
            "amount": Decimal(PRICES[int(pick() * 6)]) * quantity,
            "comment": f"box {int(pick() * 1000000)} packed by worker "
                       f"{int(pick() * 97)} on shelf {int(pick() * 8000)}"}


def make_orders():
    """200000 orders of January, February and March 2026, in no date order."""
    first = date(2026, 1, 1)
    days = random.Random(2026)
    return [make_order(n, first + timedelta(days=int(days.random() * 90)))
            for n in range(1, ROWS + 1)]


def read_csv_rows(path):
    """Read the CSV, and give every value its agreed type again."""
    with open(path, newline="", encoding="utf-8") as handle:
        return [{**row, "order_date": date.fromisoformat(row["order_date"]),
                 "quantity": int(row["quantity"]),
                 "amount": Decimal(row["amount"])}
                for row in csv.DictReader(handle)]


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, SCHEMA.names, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, default=str) + "\n")


def built(value, name):
    if value is None:
        raise NotBuilt(f"{name}: not built yet")
    return value


def run(main):
    """Run a script, and turn NotBuilt into one short line."""
    try:
        return main() or 0
    except NotBuilt as error:
        print(error)
        return 1


def size(count):
    return f"{count / 1_000_000:.2f} MB"
'''

FILES['make_orders.py'] = r'''"""The nightly export of the shop: python make_orders.py"""
import shop


def main():
    rows = shop.make_orders()
    shop.write_csv(shop.DATA / "orders.csv", rows)
    print(f"Wrote data/orders.csv: {len(rows)} orders, "
          f"{len(shop.SCHEMA)} columns")


if __name__ == "__main__":
    main()
'''

FILES['show_layout.py'] = r'''"""The same four orders in two layouts: python show_layout.py"""
import sys
from datetime import date

import columns
import shop


def main():
    names = ["order_id", "city", "quantity"]
    rows = [{name: shop.make_order(n, date(2026, 1, 1))[name]
             for name in names} for n in range(1, 5)]
    print("By row   :", " | ".join(" ".join(str(row[name]) for name in names)
                                   for row in rows))
    result = shop.built(columns.to_columns(rows), "By column")
    print("By column:", " | ".join(" ".join(map(str, values))
                                   for values in result.values()))


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['encode.py'] = r'''"""What encoding does to the city column.

    python encode.py            (the orders as they arrived)
    python encode.py --sorted   (the same values, sorted first)
"""
import sys

import columns
import shop


def main():
    rows = shop.read_csv_rows(shop.DATA / "orders.csv")
    cities = [row["city"] for row in rows]
    if "--sorted" in sys.argv:
        cities.sort()
    print(f"Values       : {len(cities)}")
    print(f"As text      : {shop.size(sum(map(len, cities)))}")
    distinct, codes = columns.dictionary_encode(cities)
    shop.built(distinct, "Dictionary   ")
    # up to 256 different values fit in a code of one byte
    print(f"Dictionary   : {len(distinct)} texts, codes "
          f"{shop.size(len(codes))}")
    runs = shop.built(columns.run_lengths(codes), "Runs         ")
    print(f"Runs         : {len(runs)}")


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['convert.py'] = r'''"""Write the same orders as JSON lines and as Parquet: python convert.py"""
import sys

import columns
import shop


def main():
    rows = shop.read_csv_rows(shop.DATA / "orders.csv")
    shop.write_jsonl(shop.DATA / "orders.jsonl", rows)
    path = shop.DATA / "orders.parquet"
    columns.write_parquet(rows, shop.SCHEMA, path)
    if not path.exists():
        raise shop.NotBuilt("Parquet: not built yet")
    print(f"Same {len(rows)} orders in three formats")
    text = (shop.DATA / "orders.csv").stat().st_size
    for name in ("orders.jsonl", "orders.csv", "orders.parquet"):
        count = (shop.DATA / name).stat().st_size
        print(f"{name:14} : {shop.size(count):>9}, "
              f"{count / text:4.0%} of the CSV")


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['city_sales.py'] = r'''"""Sales by city, from two columns of eight: python city_sales.py"""
import csv
import sys
from collections import defaultdict
from decimal import Decimal

import pyarrow.parquet as pq

import columns
import shop

NAMES = ["city", "amount"]


def add_up(pairs):
    totals = defaultdict(Decimal)
    for city, amount in pairs:
        totals[city] += Decimal(amount)
    return dict(sorted(totals.items()))


def main():
    path = shop.DATA / "orders.parquet"
    table = shop.built(columns.read_columns(path, NAMES), "Read columns")
    print(f"Columns read : {', '.join(table.column_names)}")
    meta = pq.read_metadata(path)
    chunks = [meta.row_group(g).column(c) for g in range(meta.num_row_groups)
              for c in range(meta.num_columns)]
    needed = sum(chunk.total_compressed_size for chunk in chunks
                 if chunk.path_in_schema in NAMES)
    everything = sum(chunk.total_compressed_size for chunk in chunks)
    print(f"Bytes needed : {needed / everything:.0%} of the Parquet data")
    totals = add_up(zip(table["city"].to_pylist(),
                        table["amount"].to_pylist()))
    for city, amount in totals.items():
        print(f"  {city:10} {amount:>12}")
    with open(shop.DATA / "orders.csv", newline="", encoding="utf-8") as file:
        from_csv = add_up((row["city"], row["amount"])
                          for row in csv.DictReader(file))
    print(f"Same totals from the CSV: {'yes' if from_csv == totals else 'NO'}")


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['check_types.py'] = r'''"""Which types survive the trip? python check_types.py"""
import sys

import pyarrow.csv as pacsv
import pyarrow.parquet as pq

import columns
import shop


def main():
    guessed = pacsv.read_csv(shop.DATA / "orders.csv")
    stored = pq.read_schema(shop.DATA / "orders.parquet")
    for name, schema in (("CSV", guessed.schema), ("Parquet", stored)):
        lost = shop.built(columns.lost_types(shop.SCHEMA, schema),
                          "Lost types")
        print(f"{name:7} : {len(lost)} types lost")
        for column in lost:
            print(f"          {column}: {shop.SCHEMA.field(column).type} "
                  f"became {schema.field(column).type}")
    codes = pq.read_table(shop.DATA / "orders.parquet",
                          columns=["customer_code"])["customer_code"]
    at = next(n for n, code in enumerate(codes.to_pylist()) if code[0] == "0")
    print(f"One customer code : {codes[at].as_py()}")
    print(f"After the guess   : {guessed['customer_code'][at].as_py()}")


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['anatomy.py'] = r'''"""Open the footer of a Parquet file: python anatomy.py data/orders.parquet"""
import sys

import pyarrow.parquet as pq

import shop


def main():
    if len(sys.argv) != 2:
        print("Usage: python anatomy.py FILE")
        return 2
    path = sys.argv[1]
    with open(path, "rb") as handle:
        start = handle.read(4).decode("ascii", "replace")
        handle.seek(-4, 2)
        end = handle.read(4).decode("ascii", "replace")
    meta = pq.read_metadata(path)
    print(f"First and last bytes: {ascii(start)} {ascii(end)}")
    print(f"Rows         : {meta.num_rows}")
    print(f"Row groups   : {meta.num_row_groups}")
    print(f"Columns      : {meta.num_columns}")
    print(f"Column chunks: {meta.num_row_groups * meta.num_columns}")
    chunk = meta.row_group(0).column(shop.SCHEMA.names.index("city"))
    print(f"City chunk 0 : {chunk.compression}, "
          f"{'dictionary' if chunk.has_dictionary_page else 'plain'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

FILES['one_day.py'] = r'''"""Find the orders of one day, and count the row groups it takes.

    python one_day.py data/orders.parquet 2026-02-14
"""
import sys
from datetime import date

import pyarrow.compute as pc
import pyarrow.parquet as pq

import layout
import shop


def main():
    if len(sys.argv) != 3:
        print("Usage: python one_day.py FILE DAY")
        return 2
    wanted = date.fromisoformat(sys.argv[2])
    file = pq.ParquetFile(sys.argv[1])
    total = file.metadata.num_row_groups
    ranges = shop.built(layout.value_ranges(file.metadata, "order_date"),
                        "Ranges")
    print(f"Group 0 holds: {ranges[0][0]} to {ranges[0][1]}")
    print(f"Last group   : {ranges[-1][0]} to {ranges[-1][1]}")
    keep = shop.built(layout.groups_to_read(ranges, wanted), "Groups to read")
    print(f"Groups read  : {len(keep)} of {total}")
    table = file.read_row_groups(keep, columns=["order_date"])
    found = pc.sum(pc.equal(table["order_date"], wanted)).as_py() or 0
    print(f"Orders found : {found}")
    return 0


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['sort_orders.py'] = r'''"""Write the orders again, sorted by date: python sort_orders.py"""
import sys

import pyarrow.parquet as pq

import layout
import shop


def main():
    table = pq.read_table(shop.DATA / "orders.parquet")
    path = shop.DATA / "orders_by_date.parquet"
    layout.write_sorted(table, "order_date", path)
    if not path.exists():
        raise shop.NotBuilt("Sorted file: not built yet")
    print(f"Wrote {path.as_posix()}: {pq.read_metadata(path).num_rows} orders")


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['partition.py'] = r'''"""Write the lake with one folder per month: python partition.py"""
import sys

import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.parquet as pq

import layout
import shop


def main():
    table = pq.read_table(shop.DATA / "orders_by_date.parquet")
    months = [day.isoformat()[:7] for day in table["order_date"].to_pylist()]
    table = table.append_column("month", pa.array(months))
    root = shop.LAKE / "orders"
    layout.write_partitions(table, "month", root)
    if not root.exists():
        raise shop.NotBuilt("Partitions: not built yet")
    lake = ds.dataset(root, partitioning="hive")
    for folder in sorted(root.iterdir()):
        print(f"{folder.name}: {len(list(folder.glob('*.parquet')))} file(s)")
    february = lake.get_fragments(filter=ds.field("month") == "2026-02")
    print(f"Files opened for February: {len(list(february))} "
          f"of {len(lake.files)}")
    print(f"Orders in the lake: {lake.count_rows()}")


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['add_april.py'] = r'''"""April arrives day by day, one small file each: python add_april.py"""
from datetime import date

import pyarrow as pa
import pyarrow.parquet as pq

import shop

PER_DAY = 500
NEW_COLUMN_DAY = 21  # from this day the shop also sends a coupon


def main():
    folder = shop.LAKE / "april"
    folder.mkdir(parents=True, exist_ok=True)
    number = shop.ROWS
    for day in range(1, 31):
        rows, schema = [], shop.SCHEMA
        for _ in range(PER_DAY):
            number += 1
            rows.append(shop.make_order(number, date(2026, 4, day)))
        if day >= NEW_COLUMN_DAY:
            schema = schema.append(pa.field("coupon", pa.string()))
            for at, row in enumerate(rows):
                row["coupon"] = "SPRING" if at % 10 == 0 else "NONE"
        pq.write_table(pa.Table.from_pylist(rows, schema=schema),
                       folder / f"2026-04-{day:02}.parquet")
    print("Wrote 30 daily files to lake/april")


if __name__ == "__main__":
    main()
'''

FILES['read_april.py'] = r'''"""Read every file of April as one table: python read_april.py"""
import sys

import layout
import shop


def main():
    files = sorted((shop.LAKE / "april").glob("*.parquet"))
    print(f"Files   : {len(files)}")
    table = shop.built(layout.read_together(files), "Table   ")
    print(f"Orders  : {table.num_rows}")
    print(f"Columns : {table.num_columns}")
    print(f"Coupon  : unknown for {table['coupon'].null_count} old orders")


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['compact.py'] = r'''"""Join the small files of April into one: python compact.py

Run it when nobody reads the folder: between the last two steps a reader could
see the new file and the old ones together.
"""
import sys

import pyarrow.parquet as pq

import layout
import shop


def main():
    folder = shop.LAKE / "april"
    files = sorted(folder.glob("*.parquet"))
    small = shop.built(layout.small_files(files), "Small files")
    print(f"Files before : {len(files)}, small: {len(small)}")
    if len(small) < 2:
        print("Nothing to join")
        return
    table = shop.built(layout.read_together(small), "Table")
    temporary = folder / "joined.tmp"
    pq.write_table(table, temporary)
    if pq.read_metadata(temporary).num_rows != table.num_rows:
        raise SystemExit("The new file is not complete, nothing was deleted")
    before = sum(file.stat().st_size for file in small)
    temporary.replace(folder / "2026-04-joined.parquet")
    for file in small:
        if file.name != "2026-04-joined.parquet":
            file.unlink()
    files = sorted(folder.glob("*.parquet"))
    after = sum(file.stat().st_size for file in files)
    print(f"Files after  : {len(files)}")
    print(f"Orders       : {table.num_rows}")
    print(f"Size         : {'smaller' if after < before else 'not smaller'} "
          "than the small files together")


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['.vscode/settings.json'] = r'''{
  "editor.quickSuggestions": {"other": "off", "comments": "off", "strings": "off"},
  "editor.suggestOnTriggerCharacters": false,
  "editor.acceptSuggestionOnEnter": "off",
  "editor.parameterHints.enabled": false,
  "editor.inlineSuggest.enabled": false,
  "editor.autoClosingBrackets": "never",
  "editor.autoClosingQuotes": "never",
  "editor.formatOnSave": false,
  "files.autoSave": "off"
}
'''


def write_tree(folder):
    """Write a clean source tree. The folder must not exist yet."""
    folder.mkdir(parents=True)
    for name, text in FILES.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    return folder


def main():
    parser = argparse.ArgumentParser(description="Prepare lecture 40")
    parser.add_argument("--root", default=".",
                        help="folder that holds lecture-40")
    parser.add_argument("--reset", action="store_true",
                        help="delete the project and start again from p01")
    options = parser.parse_args()
    folder = Path(options.root) / FOLDER
    if folder.exists():
        if not options.reset:
            print(f"{FOLDER} exists already. Continue working in it.")
            print("To delete it and start again from p01, add --reset.")
            return 1
        shutil.rmtree(folder)
    write_tree(folder)
    print(f"Wrote a clean source tree: {len(FILES)} files")
    print(f"Ready: cd {FOLDER}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
