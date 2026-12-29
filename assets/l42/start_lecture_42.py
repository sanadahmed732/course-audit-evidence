"""Lecture 42 start script. Run it ONCE, OFF CAMERA, before page p01.

    python start_lecture_42.py

Run it in /c/de-course. Creates the source tree of the lecture in the folder
lecture-42: code only, no data files. Both parts of the lecture work in this
one folder, so it is never run again between them.

Everything runs on this computer. No cloud service is contacted, no credential
is created, and no cloud behaviour is tested.

The lecture needs four libraries, with the exact versions of requirements.txt.
Install them once, off camera, in the virtual environment of the course:

    python -m pip install -r lecture-42/requirements.txt

It refuses to touch an existing folder. --reset deletes the whole folder and
starts again from page p01. ASCII output only.
"""
import argparse
import shutil
import sys
from pathlib import Path

FOLDER = "lecture-42"
FILES = {}

FILES['requirements.txt'] = r'''deltalake==1.7.0
pyiceberg[pyarrow]==0.12.0
duckdb==2.0.1
pyarrow==27.0.0
'''

FILES['medallion.py'] = r'''"""Part one: six steps through bronze, silver and gold, on Delta tables."""
import json

import duckdb
from deltalake import DeltaTable, write_deltalake


def to_bronze(rows, source_file):
    """Keep every row as it arrived, plus where it came from."""
    bronze = None
    # the text itself, its file, and its line in that file
    return bronze


def append(path, table):
    """Add rows to a Delta table, as one commit."""
    # new files first, then one new line in the log


def newest(rows):
    """Return one row for every order: its latest version."""
    latest = None
    # number the versions of each order, keep number one
    return latest


def merge(path, rows):
    """Insert new orders, update changed ones, and leave the rest alone."""
    result = None
    # match by order, and never let an old version win
    return result


def sales_by_city(silver):
    """The gold table: one line for every city, cancelled orders out."""
    gold = None
    # one question, already answered
    return gold


def read_version(path, version):
    """Open the table as it was at an older version."""
    old = None
    # every commit is still a readable table
    return old
'''

FILES['tables.py'] = r'''"""Part two: six steps with a catalog and Iceberg tables."""
import duckdb
from pyiceberg.types import StringType


def swap_pointer(db, name, old, new):
    """Move a table name from the old metadata file to the new one."""
    swapped = None
    # only when the name still points to the file we started from
    return swapped


def publish(catalog, name, rows):
    """Replace the content of a table that readers find by its name."""
    table = None
    # ask the catalog, never build the path yourself
    return table


def add_column(table, name):
    """Add an empty text column, without touching the data files."""
    # a change of the metadata only


def read_snapshot(table, position):
    """Read the table as it was at one entry of its history."""
    old = None
    # the history gives the id, the scan takes it
    return old


def set_owner(table, owner):
    """Write the owner into the table itself."""
    # a commit without any data


def sales_gap(silver, gold):
    """Silver total minus gold total. Zero means that they agree."""
    gap = None
    # two tables, two formats, one question
    return gap
'''

FILES['shop.py'] = r'''"""Practice orders, table paths and shared helpers. Invented data only."""
import json
import random
import sys
from decimal import Decimal
from pathlib import Path

import pyarrow as pa
from deltalake import DeltaTable

LANDING = Path("landing")
BRONZE = "lake/bronze/orders"
SILVER = "lake/silver/orders"
GOLD = "lake/gold/sales_by_city"
CITIES = ["Cairo", "Alexandria", "Tanta", "Zifta"]
PRICES = ["45.50", "120.00", "89.75", "15.25", "230.00", "64.99"]
SILVER_SCHEMA = pa.schema([
    ("order_id", pa.string()), ("city", pa.string()),
    ("amount", pa.decimal128(10, 2)), ("status", pa.string()),
    ("updated_at", pa.string()), ("line", pa.int64())])


class NotBuilt(Exception):
    """A function of the lesson still has no answer in it."""


def order(n, day, status="paid"):
    """One order. The same input always gives the same order."""
    pick = random.Random(n).random
    amount = Decimal(PRICES[int(pick() * 6)]) * (int(pick() * 3) + 1)
    return {"order_id": f"O-{n:05}", "city": CITIES[int(pick() * 4)],
            "amount": str(amount), "status": status,
            "updated_at": f"{day}T{8 + n % 12:02}:{n % 60:02}:00"}


def day_rows(day):
    """What the shop exports on each practice day."""
    if day == "2026-06-01":
        rows = [order(n, day) for n in range(1, 301)]
        rows[9]["amount"] = "-45.50"
        rows[49]["city"] = ""
        rows[119]["amount"] = "twelve"
        return rows
    if day == "2026-06-02":
        rows = [order(n, day) for n in range(301, 501)]
        rows += [order(n, day, "shipped") for n in range(1, 31) if n != 10]
        # The same order twice in one file, and an old version arriving late.
        rows.append({**order(301, day, "cancelled"),
                     "updated_at": f"{day}T23:00:00"})
        rows.append({**order(302, day), "amount": "1.00",
                     "updated_at": "2026-06-01T00:00:00"})
        return rows
    rows = [order(n, day) for n in range(501, 751)]
    rows += [order(n, day, "cancelled") for n in range(100, 116)]
    rows.append(order(10, day))  # the shop repaired a bad order
    return rows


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


def exists(path):
    return DeltaTable.is_deltatable(path)


def read(path, version=None):
    """Read a Delta table as an Arrow table with ordinary text columns."""
    table = DeltaTable(path, version=version).to_pyarrow_table(
        engine="datafusion")
    return table.cast(pa.schema([
        pa.field(field.name, pa.string() if pa.types.is_string_view(field.type)
                 else field.type) for field in table.schema]))


def read_landing(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines]


if __name__ == "__main__":
    sys.exit("Helpers only. Run another script.")
'''

FILES['make_landing.py'] = r'''"""The shop exports three practice days: python make_landing.py"""
import json

import shop


def main():
    shop.LANDING.mkdir(exist_ok=True)
    for day in ("2026-06-01", "2026-06-02", "2026-06-03"):
        rows = shop.day_rows(day)
        path = shop.LANDING / f"orders_{day}.jsonl"
        path.write_text("".join(json.dumps(row) + "\n" for row in rows),
                        encoding="utf-8", newline="\n")
        print(f"{path.as_posix()}: {len(rows)} lines")


if __name__ == "__main__":
    main()
'''

FILES['bronze.py'] = r'''"""Load one landing file into bronze.

    python bronze.py landing/orders_2026-06-01.jsonl
"""
import sys
from pathlib import Path

import pyarrow as pa
from deltalake import DeltaTable

import medallion
import shop


def main():
    if len(sys.argv) != 2:
        print("Usage: python bronze.py FILE")
        return 2
    name = Path(sys.argv[1]).name
    if shop.exists(shop.BRONZE):
        loaded = set(shop.read(shop.BRONZE)["source_file"].to_pylist())
        if name in loaded:
            print(f"Bronze   : {name} was loaded before, nothing to do")
            return 0
    rows = shop.built(medallion.to_bronze(shop.read_landing(sys.argv[1]),
                                          name), "Bronze   ")
    print(f"Prepared : {len(rows)} rows, columns {', '.join(rows[0])}")
    medallion.append(shop.BRONZE, pa.Table.from_pylist(rows))
    if not shop.exists(shop.BRONZE):
        raise shop.NotBuilt("Append   : not built yet")
    table = DeltaTable(shop.BRONZE)
    print(f"Bronze   : version {table.version()}, {table.count()} rows")
    return 0


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['silver.py'] = r'''"""Build silver from bronze: python silver.py

It reads all of bronze every time. The merge decides what is really new.
"""
import json
import sys
from decimal import Decimal, InvalidOperation

import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

import medallion
import shop


def parse(text, line):
    """Return a typed row, or None when the row breaks a rule."""
    row = json.loads(text)
    try:
        amount = Decimal(row["amount"])
    except InvalidOperation:
        return None
    if amount <= 0 or not row["city"] or not row["order_id"]:
        return None
    return {**row, "amount": amount, "line": line}


def main():
    bronze = shop.read(shop.BRONZE)
    parsed = [parse(text, line) for text, line in zip(
        bronze["payload"].to_pylist(), bronze["line"].to_pylist())]
    good = [row for row in parsed if row is not None]
    print(f"Bronze   : {len(parsed)} rows, {len(parsed) - len(good)} "
          "break a rule and stay in bronze only")
    rows = shop.built(medallion.newest(
        pa.Table.from_pylist(good, schema=shop.SILVER_SCHEMA)), "Newest   ")
    print(f"Newest   : {rows.num_rows} orders")
    if not shop.exists(shop.SILVER):
        write_deltalake(shop.SILVER, shop.SILVER_SCHEMA.empty_table())
    result = shop.built(medallion.merge(shop.SILVER, rows), "Merge    ")
    print(f"Merge    : {result['num_target_rows_inserted']} inserted, "
          f"{result['num_target_rows_updated']} updated")
    table = DeltaTable(shop.SILVER)
    print(f"Silver   : version {table.version()}, {table.count()} orders")
    return 0


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['gold.py'] = r'''"""Build and show gold: python gold.py"""
import sys

from deltalake import DeltaTable, write_deltalake

import medallion
import shop


def main():
    gold = shop.built(medallion.sales_by_city(shop.read(shop.SILVER)),
                      "Gold     ")
    write_deltalake(shop.GOLD, gold, mode="overwrite")
    rows = shop.read(shop.GOLD).to_pylist()
    for row in rows:
        print(f"{row['city']:10} {row['orders']:>4} {row['sales']:>10}")
    print(f"{'Total':10} {sum(row['orders'] for row in rows):>4} "
          f"{sum(row['sales'] for row in rows):>10}")
    print(f"Gold     : version {DeltaTable(shop.GOLD).version()}")
    return 0


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['history.py'] = r'''"""The commits of silver, newest first.

    python history.py              (the list of versions)
    python history.py compare 3    (version 3 against now)
    python history.py restore 3    (bring version 3 back, as a new commit)
"""
import sys

from deltalake import DeltaTable

import medallion
import shop


def total(table):
    return f"{table.num_rows} orders, {sum(table['amount'].to_pylist())}"


def main():
    table = DeltaTable(shop.SILVER)
    if len(sys.argv) == 1:
        for entry in table.history():
            print(f"version {entry['version']}: {entry['operation']}")
        return 0
    if len(sys.argv) != 3 or sys.argv[1] not in ("compare", "restore"):
        print(__doc__.strip())
        return 2
    version = int(sys.argv[2])
    if sys.argv[1] == "restore":
        table.restore(version)
        print(f"Restored : version {version}, saved as version "
              f"{DeltaTable(shop.SILVER).version()}")
        return 0
    old = shop.built(medallion.read_version(shop.SILVER, version),
                     "Old table")
    print(f"Version {version}: {total(old)}")
    print(f"Now      : {total(shop.read(shop.SILVER))}")
    return 0


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['bad_update.py'] = r'''"""A colleague forgets the WHERE part of an update."""
from deltalake import DeltaTable

import shop


def main():
    result = DeltaTable(shop.SILVER).update(updates={"amount": "0"})
    print(f"Updated {result['num_updated_rows']} orders, amount = 0")


if __name__ == "__main__":
    main()
'''

FILES['lesson_catalog.py'] = r'''"""A SMALL LOCAL CATALOG for this lesson. It is not a product.

A catalog answers one question: which metadata file is the table now? This one
keeps the answer in lake/catalog.db, with the sqlite3 module of Python. The
local catalog that comes with PyIceberg needs one more library, which this
lesson does not install.
"""
import sqlite3
from contextlib import closing
from pathlib import Path

from pyiceberg.catalog import MetastoreCatalog
from pyiceberg.exceptions import (CommitFailedException, NoSuchNamespaceError,
                                  NoSuchTableError, TableAlreadyExistsError)
from pyiceberg.serializers import FromInputFile
from pyiceberg.table import CommitTableResponse, Table

import shop
import tables

DB = Path("lake") / "catalog.db"
SCHEMA = """
CREATE TABLE IF NOT EXISTS namespaces (name TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS tables (name TEXT PRIMARY KEY,
                                   location TEXT NOT NULL);
"""


def connect():
    DB.parent.mkdir(exist_ok=True)
    db = sqlite3.connect(DB)
    db.executescript(SCHEMA)
    return db


class LessonCatalog(MetastoreCatalog):
    """Table names on one side, metadata files on the other."""

    def __init__(self):
        super().__init__("lesson")

    def pointers(self):
        with closing(connect()) as db:
            return dict(db.execute("SELECT name, location FROM tables "
                                   "ORDER BY name"))

    def create_namespace(self, namespace, properties=None):
        with closing(connect()) as db, db:
            db.execute("INSERT OR IGNORE INTO namespaces VALUES (?)",
                       (".".join(self.identifier_to_tuple(namespace)),))

    def load_namespace_properties(self, namespace):
        name = ".".join(self.identifier_to_tuple(namespace))
        with closing(connect()) as db:
            if not db.execute("SELECT 1 FROM namespaces WHERE name = ?",
                              (name,)).fetchone():
                raise NoSuchNamespaceError(name)
        return {"location": f"lake/iceberg/{name}"}

    def create_table(self, identifier, schema, location=None, **options):
        staged = self._create_staged_table(identifier, schema, location,
                                           **options)
        self._write_metadata(staged.metadata, staged.io,
                             staged.metadata_location)
        name = ".".join(self.identifier_to_tuple(identifier))
        try:
            with closing(connect()) as db, db:
                db.execute("INSERT INTO tables VALUES (?, ?)",
                           (name, staged.metadata_location))
        except sqlite3.IntegrityError as error:
            raise TableAlreadyExistsError(name) from error
        return self.load_table(identifier)

    def load_table(self, identifier):
        parts = self.identifier_to_tuple(identifier)
        location = self.pointers().get(".".join(parts))
        if location is None:
            raise NoSuchTableError(".".join(parts))
        io = self._load_file_io(location=location)
        return Table(parts, FromInputFile.table_metadata(
            io.new_input(location)), location, io, self)

    def commit_table(self, table, requirements, updates):
        """Write new metadata beside the old one, then swap the pointer."""
        current = self.load_table(table.name())
        staged = self._update_and_stage_table(current, table.name(),
                                              requirements, updates)
        if staged.metadata != current.metadata:
            self._write_metadata(staged.metadata, staged.io,
                                 staged.metadata_location)
            name = ".".join(table.name())
            with closing(connect()) as db, db:
                swapped = shop.built(tables.swap_pointer(
                    db, name, current.metadata_location,
                    staged.metadata_location), "Swap     ")
            if not swapped:
                raise CommitFailedException(f"{name} was changed meanwhile")
        return CommitTableResponse(metadata=staged.metadata,
                                   metadata_location=staged.metadata_location)

    def list_tables(self, namespace):
        start = ".".join(self.identifier_to_tuple(namespace)) + "."
        return [tuple(name.split(".")) for name in self.pointers()
                if name.startswith(start)]

    def list_namespaces(self, namespace=()):
        with closing(connect()) as db:
            return [(name,) for (name,) in
                    db.execute("SELECT name FROM namespaces ORDER BY name")]

    def drop_table(self, identifier):
        with closing(connect()) as db, db:
            db.execute("DELETE FROM tables WHERE name = ?",
                       (".".join(self.identifier_to_tuple(identifier)),))

    def _not_here(self, *args, **options):
        raise NotImplementedError("The lesson catalog does not need this")

    drop_namespace = rename_table = register_table = _not_here
    update_namespace_properties = _not_here
    drop_view = list_views = load_view = register_view = _not_here
    view_exists = _not_here


'''

FILES['race.py'] = r'''"""Two writers start from the same pointer: python race.py"""
import sys
from contextlib import closing

import shop
import tables
from lesson_catalog import connect


def main():
    with closing(connect()) as db:
        db.execute("INSERT OR REPLACE INTO tables VALUES "
                   "('practice.race', 'file-1')")
        for writer, new in (("A", "file-2-from-A"), ("B", "file-2-from-B")):
            done = shop.built(tables.swap_pointer(db, "practice.race",
                                                  "file-1", new), "Swap")
            print(f"Writer {writer}: {'accepted' if done else 'refused'}")
        now = db.execute("SELECT location FROM tables WHERE name = "
                         "'practice.race'").fetchone()[0]
        print(f"The name points to {now}")
        db.rollback()  # practice only, nothing is kept
    return 0


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['publish.py'] = r'''"""Publish silver as the Iceberg table sales.orders: python publish.py"""
import sys
import warnings

import shop
import tables
from lesson_catalog import LessonCatalog

NAME = "sales.orders"


def main():
    # The first publish replaces an empty table, and that is fine.
    warnings.filterwarnings("ignore", message="Delete operation did not match")
    catalog = LessonCatalog()
    rows = shop.read(shop.SILVER).drop_columns(["line"])
    catalog.create_namespace("sales")
    if not catalog.table_exists(NAME):
        catalog.create_table(NAME, rows.schema)
        print(f"Created  : {NAME}")
    table = shop.built(tables.publish(catalog, NAME, rows), "Publish  ")
    print(f"Published: {table.scan().to_arrow().num_rows} orders in {NAME}")
    return 0


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['find.py'] = r'''"""Where is a table? python find.py sales.orders"""
import sys
from pathlib import Path

from lesson_catalog import LessonCatalog


def main():
    if len(sys.argv) != 2:
        print("Usage: python find.py NAME")
        return 2
    catalog = LessonCatalog()
    location = catalog.pointers().get(sys.argv[1])
    if location is None:
        print("No such name in the catalog")
        return 1
    table = catalog.load_table(sys.argv[1])
    folder = Path(location).parent
    print(f"Pointer  : {folder.as_posix()}/{Path(location).name[:5]}...json")
    print(f"Metadata : {len(list(folder.glob('*.metadata.json')))} versions, "
          "all still there")
    print(f"Files    : {len(list(table.scan().plan_files()))} data file(s) "
          "in use")
    print(f"Columns  : {', '.join(table.schema().column_names)}")
    print(f"Owner    : {table.properties.get('owner', 'nobody')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

FILES['add_coupon.py'] = r'''"""The shop starts to send a coupon: python add_coupon.py"""
import sys

import pyarrow as pa

import shop
import tables
from lesson_catalog import LessonCatalog
from publish import NAME


def main():
    catalog = LessonCatalog()
    table = catalog.load_table(NAME)
    before = {task.file.file_path for task in table.scan().plan_files()}
    if "coupon" not in table.schema().column_names:
        tables.add_column(table, "coupon")
    table = catalog.load_table(NAME)
    if "coupon" not in table.schema().column_names:
        raise shop.NotBuilt("Coupon   : not built yet")
    after = {task.file.file_path for task in table.scan().plan_files()}
    print(f"Data files rewritten: {len(before - after)}")
    rows = [{**shop.order(n, "2026-06-04"), "coupon": "SUMMER"}
            for n in range(751, 771)]
    new = pa.Table.from_pylist(rows)
    amounts = pa.array([row["amount"] for row in rows]).cast(
        pa.decimal128(10, 2))
    table.append(new.set_column(new.schema.get_field_index("amount"),
                                "amount", amounts))
    coupons = table.scan().to_arrow()["coupon"]
    print(f"Orders   : {len(coupons)}, coupon unknown for "
          f"{coupons.null_count}")
    return 0


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['snapshots.py'] = r'''"""Every state of sales.orders: python snapshots.py"""
import sys

import shop
import tables
from lesson_catalog import LessonCatalog
from publish import NAME


def main():
    table = LessonCatalog().load_table(NAME)
    for position in range(len(table.history())):
        old = shop.built(tables.read_snapshot(table, position), "Snapshot")
        print(f"Snapshot {position + 1}: {old.num_rows} orders")
    return 0


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['two_writers.py'] = r'''"""Two jobs open the same Iceberg table, then both append."""
import logging
import sys

import pyarrow.compute as pc

from lesson_catalog import LessonCatalog
from publish import NAME


def main():
    logging.basicConfig(stream=sys.stdout, format="[%(levelname)s] %(message)s")
    catalog = LessonCatalog()
    first, second = catalog.load_table(NAME), catalog.load_table(NAME)
    rows = first.scan().to_arrow()
    print(f"Before   : {rows.num_rows} orders", flush=True)
    sample = rows.filter(pc.field("order_id") == "O-00001")
    first.append(sample.set_column(0, "order_id", [["O-90001"]]))
    print("Job one  : committed", flush=True)
    second.append(sample.set_column(0, "order_id", [["O-90002"]]))
    print("Job two  : committed after it saw the change", flush=True)
    names = catalog.load_table(NAME).scan().to_arrow()["order_id"].to_pylist()
    print(f"After    : {len(names)} orders, both new ones inside: "
          f"{'yes' if {'O-90001', 'O-90002'} <= set(names) else 'NO'}")


if __name__ == "__main__":
    main()
'''

FILES['owner.py'] = r'''"""Sign a table: python owner.py sales-team"""
import sys

import shop
import tables
from lesson_catalog import LessonCatalog
from publish import NAME


def main():
    if len(sys.argv) != 2:
        print("Usage: python owner.py TEAM")
        return 2
    catalog = LessonCatalog()
    tables.set_owner(catalog.load_table(NAME), sys.argv[1])
    owner = catalog.load_table(NAME).properties.get("owner")
    print(f"Owner of {NAME}: {shop.built(owner, 'Owner')}")
    return 0


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['reconcile.py'] = r'''"""Silver (Iceberg) against gold (Delta), read by DuckDB.

    python reconcile.py
"""
import sys

import shop
import tables
from lesson_catalog import LessonCatalog
from publish import NAME


def main():
    silver = LessonCatalog().load_table(NAME).scan().to_arrow()
    gold = shop.read(shop.GOLD)
    print(f"Silver   : Iceberg, {silver.num_rows} orders")
    print(f"Gold     : Delta, {gold.num_rows} cities")
    gap = shop.built(tables.sales_gap(silver, gold), "Gap      ")
    print(f"Gap      : {gap}")
    print(f"Result   : {'MATCH' if gap == 0 else 'MISMATCH'}")
    return 0 if gap == 0 else 1


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['rebuild.py'] = r'''"""Throw silver and gold away, and build them from bronze again."""
import shutil
import sys

import gold
import publish
import shop
import silver


def main():
    for path in (shop.SILVER, shop.GOLD):
        shutil.rmtree(path)
        print(f"Deleted  : {path}")
    return (shop.run(silver.main) or shop.run(gold.main)
            or shop.run(publish.main))


if __name__ == "__main__":
    sys.exit(main())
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
    parser = argparse.ArgumentParser(description="Prepare lecture 42")
    parser.add_argument("--root", default=".",
                        help="folder that holds lecture-42")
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
