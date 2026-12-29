"""Lecture 42 part two checker. Run inside lecture-42:

    python ../check_lecture_42_part_two.py

0 of 6 is the expected result before you type anything.
"""
import os
import sqlite3
import sys
from decimal import Decimal
from types import SimpleNamespace

import pyarrow as pa

sys.dont_write_bytecode = True
sys.path.insert(0, os.getcwd())
try:
    import tables
except ModuleNotFoundError:
    sys.exit("tables.py was not found. Run this inside lecture-42.")


class FakeTable:
    # Remembers what the function asked for.
    def __init__(self):
        self.calls = []

    def overwrite(self, rows):
        self.calls.append(("overwrite", rows))

    def append(self, rows):
        self.calls.append(("append", rows))

    def update_schema(self):
        return self

    def add_column(self, name, kind):
        self.calls.append(("column", name, str(kind)))
        return self

    def commit(self):
        self.calls.append(("commit",))

    def history(self):
        return [SimpleNamespace(snapshot_id=n) for n in (501, 77, 903)]

    def scan(self, snapshot_id=None):
        return SimpleNamespace(to_arrow=lambda: snapshot_id)

    def transaction(self):
        return self

    def set_properties(self, **properties):
        self.calls.append(("properties", properties))
        return self

    def commit_transaction(self):
        self.calls.append(("commit",))


def pointer():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE tables (name TEXT PRIMARY KEY, location TEXT)")
    db.executemany("INSERT INTO tables VALUES (?, ?)",
                   [("s.t", "v1"), ("s.other", "v1")])
    assert tables.swap_pointer(db, "s.t", "v1", "v2") is True, \
        "the first writer must be accepted"
    assert tables.swap_pointer(db, "s.t", "v1", "v3") is False, \
        "the second writer started from an old file, refuse it"
    assert dict(db.execute("SELECT name, location FROM tables")) == \
        {"s.t": "v2", "s.other": "v1"}, "only s.t may move, and only once"


def publishing():
    table, asked = FakeTable(), []

    def load_table(name):
        asked.append(name)
        return table

    result = tables.publish(SimpleNamespace(load_table=load_table), "a.b", 5)
    assert asked == ["a.b"], "ask the catalog for the table by name"
    assert table.calls == [("overwrite", 5)], "replace the rows, do not append"
    assert result is table, "return the table"


def evolving():
    table = FakeTable()
    tables.add_column(table, "extra")
    assert table.calls, "nothing was changed"
    assert table.calls == [("column", "extra", "string"), ("commit",)], \
        "add one text column, then commit"


def snapshot():
    assert tables.read_snapshot(FakeTable(), 1) == 77, \
        "expected the second entry of the history"
    assert tables.read_snapshot(FakeTable(), 0) == 501, \
        "expected the first entry of the history"


def owner():
    table = FakeTable()
    tables.set_owner(table, "team")
    assert table.calls, "nothing was changed"
    assert table.calls == [("properties", {"owner": "team"}), ("commit",)], \
        "set the property owner, then commit"


def gap():
    money = pa.decimal128(10, 2)
    silver = pa.table({"amount": pa.array([Decimal("5.00"), Decimal("2.50"),
                                           Decimal("9.00")], money),
                       "status": ["paid", "shipped", "cancelled"]})
    gold = pa.table({"sales": pa.array([Decimal("7.50")], money)})
    assert tables.sales_gap(silver, gold) == 0, \
        "cancelled orders are not in gold, leave them out"
    less = pa.table({"sales": pa.array([Decimal("7.00")], money)})
    assert tables.sales_gap(silver, less) == Decimal("0.50"), \
        "expected silver minus gold"


CHECKS = [("swap pointer", pointer), ("publish", publishing),
          ("add column", evolving), ("snapshot", snapshot),
          ("owner", owner), ("sales gap", gap)]


def main():
    passed = 0
    for name, check in CHECKS:
        try:
            check()
        except Exception as error:
            print(f"FAIL - {name} ({ascii(str(error))[1:-1]})")
        else:
            passed += 1
            print(f"PASS - {name}")
    print(f"{passed} of {len(CHECKS)} passed")
    return 0 if passed == len(CHECKS) else 1


if __name__ == "__main__":
    sys.exit(main())
