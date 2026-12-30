"""Lecture 40 part one checker. Run inside lecture-40:

    python ../check_lecture_40.py

0 of 6 is the expected result before you type anything.
"""
import os
import sys
import tempfile
import time
from decimal import Decimal
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

sys.dont_write_bytecode = True
sys.path.insert(0, os.getcwd())
try:
    import columns
except ModuleNotFoundError:
    sys.exit("columns.py was not found. Run this inside lecture-40.")


SCHEMA = pa.schema([("code", pa.string()), ("price", pa.decimal128(8, 2)),
                    ("n", pa.int64())])
ROWS = [{"code": f"{n:04}", "price": Decimal("1.10"), "n": n}
        for n in range(5)]


def pivot():
    rows = [{"a": 1, "b": "x"}, {"a": 2, "b": "y"}, {"a": 3, "b": "z"}]
    assert columns.to_columns(rows) == {"a": [1, 2, 3], "b": ["x", "y", "z"]}, \
        "expected one list per column, in row order"


def dictionary():
    distinct, codes = columns.dictionary_encode(["x", "y", "x", "z", "y"])
    assert distinct == ["x", "y", "z"], "keep every text once, first seen first"
    assert codes == [0, 1, 0, 2, 1], "write the position of each text"


def runs():
    assert columns.run_lengths([7, 7, 7, 2, 7]) == [(7, 3), (2, 1), (7, 1)], \
        "count neighbours only, a later 7 starts a new run"
    assert columns.run_lengths([]) == [], "no values, no runs"


def write():
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "t.parquet"
        columns.write_parquet(ROWS, SCHEMA, path)
        assert path.exists(), "the file was not written"
        meta = pq.read_metadata(path)
        assert pq.read_schema(path) == SCHEMA, "the agreed schema was not used"
        assert meta.row_group(0).column(0).compression == "ZSTD", \
            "compress with zstd"
        many = [{"code": "a", "price": Decimal(1), "n": n}
                for n in range(columns.ROW_GROUP + 1)]
        columns.write_parquet(many, SCHEMA, path)
        assert pq.read_metadata(path).num_row_groups == 2, \
            "use ROW_GROUP rows in every group"


def _read_retry(path, tries=20):
    """Windows can still hold the write handle for a moment after it is closed.
    WinError 32 is that moment, not a fault in read_columns: wait it out."""
    for attempt in range(tries):
        try:
            return columns.read_columns(path, ["n", "code"])
        except OSError as error:
            if getattr(error, "winerror", None) != 32 or attempt == tries - 1:
                raise
            time.sleep(0.15)


def read():
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "t.parquet"
        with open(path, "wb") as handle:
            pq.write_table(pa.Table.from_pylist(ROWS, schema=SCHEMA), handle)
        table = _read_retry(path)
        assert table is not None, "nothing was read"
        assert sorted(table.column_names) == ["code", "n"], \
            "read only the columns that were asked for"
        assert table.num_rows == 5, "all the rows are needed"


def types():
    guess = pa.schema([("n", pa.int64()), ("code", pa.int64()),
                       ("price", pa.float64())])
    assert columns.lost_types(SCHEMA, guess) == ["code", "price"], \
        "compare by name, and keep the order of the agreed schema"
    assert columns.lost_types(SCHEMA, SCHEMA) == [], "nothing was lost here"


CHECKS = [("columns", pivot), ("dictionary", dictionary),
          ("run lengths", runs), ("write parquet", write),
          ("read columns", read), ("types", types)]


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
