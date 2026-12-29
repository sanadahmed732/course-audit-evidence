"""Lecture 42 part one checker. Run inside lecture-42:

    python ../check_lecture_42.py

0 of 6 is the expected result before you type anything.
"""
import json
import os
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

sys.dont_write_bytecode = True
sys.path.insert(0, os.getcwd())
try:
    import medallion
except ModuleNotFoundError:
    sys.exit("medallion.py was not found. Run this inside lecture-42.")


NUMBERS = [("a", "X", "1.50", "paid", "2026-01-01", 1),
           ("a", "X", "2.50", "paid", "2026-01-03", 2),
           ("a", "X", "9.99", "paid", "2026-01-02", 3),
           ("b", "Y", "4.00", "paid", "2026-01-01", 4),
           ("b", "Y", "5.00", "paid", "2026-01-01", 5)]


def orders(rows):
    names = ["order_id", "city", "amount", "status", "updated_at", "line"]
    return pa.Table.from_pylist(
        [{**dict(zip(names, row)), "amount": Decimal(row[2])} for row in rows],
        schema=pa.schema([("order_id", pa.string()), ("city", pa.string()),
                          ("amount", pa.decimal128(10, 2)),
                          ("status", pa.string()), ("updated_at", pa.string()),
                          ("line", pa.int64())]))


def read(path):
    return DeltaTable(path).to_pyarrow_table(engine="datafusion").to_pylist()


def in_folder(test):
    def check():
        with tempfile.TemporaryDirectory() as folder:
            test(str(Path(folder) / "table"))
    return check


def bronze():
    rows = medallion.to_bronze([{"id": 7, "amount": "bad"}, {"id": 8}], "f.x")
    assert rows is not None and len(rows) == 2, "keep every row, bad ones too"
    assert set(rows[0]) == {"payload", "source_file", "line"}, \
        "expected the columns payload, source_file and line"
    assert json.loads(rows[0]["payload"]) == {"id": 7, "amount": "bad"}, \
        "the payload must hold the whole row, unchanged"
    assert (rows[1]["source_file"], rows[1]["line"]) == ("f.x", 2), \
        "lines are counted from 1"


def append(path):
    for _ in range(2):
        medallion.append(path, orders(NUMBERS[:1]))
    assert DeltaTable.is_deltatable(path), "no table was written"
    assert DeltaTable(path).version() == 1, "expected one commit per call"
    assert len(read(path)) == 2, "the second call must add, not replace"


def newest():
    latest = medallion.newest(orders(NUMBERS))
    assert latest is not None, "nothing was returned"
    found = {row["order_id"]: str(row["amount"]) for row in latest.to_pylist()}
    assert latest.num_rows == 2, "expected one row per order"
    assert found == {"a": "2.50", "b": "5.00"}, \
        "latest time wins, and the later line breaks a tie"


def merging(path):
    write_deltalake(path, orders([NUMBERS[0], NUMBERS[3]]))
    result = medallion.merge(path, orders([
        NUMBERS[1], ("b", "Y", "7.00", "paid", "2025-12-31", 1),
        ("c", "Z", "3.00", "paid", "2026-01-01", 1)]))
    assert result is not None, "nothing was merged"
    found = {row["order_id"]: str(row["amount"]) for row in read(path)}
    assert found.get("a") == "2.50", "a newer version must update"
    assert found.get("b") == "4.00", "an older version must not win"
    assert found.get("c") == "3.00", "a new order must be inserted"


def gold():
    table = medallion.sales_by_city(orders([
        NUMBERS[0], NUMBERS[1], ("z", "X", "8.00", "cancelled", "1", 1),
        NUMBERS[3], ("n", "A", "1.00", "paid", "1", 1)]))
    assert table is not None, "nothing was returned"
    assert [(row["city"], row["orders"], str(row["sales"]))
            for row in table.to_pylist()] == \
        [("A", 1, "1.00"), ("X", 2, "4.00"), ("Y", 1, "4.00")], \
        "expected orders and sales per city, sorted, without cancelled"


def travel(path):
    write_deltalake(path, orders(NUMBERS[:1]))
    write_deltalake(path, orders(NUMBERS[:4]), mode="overwrite")
    old = medallion.read_version(path, 0)
    assert old is not None, "nothing was read"
    assert old.num_rows == 1, "version 0 had one row"
    assert medallion.read_version(path, 1).num_rows == 4, \
        "version 1 had four rows"


CHECKS = [("bronze rows", bronze), ("append", in_folder(append)),
          ("newest", newest), ("merge", in_folder(merging)),
          ("gold", gold), ("time travel", in_folder(travel))]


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
