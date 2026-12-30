"""Lecture 40 part two checker. Run inside lecture-40:

    python ../check_lecture_40_part_two.py

0 of 6 is the expected result before you type anything.
"""
import os
import sys
import tempfile
from pathlib import Path

import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.parquet as pq

sys.dont_write_bytecode = True
sys.path.insert(0, os.getcwd())
try:
    import layout
except ModuleNotFoundError:
    sys.exit("layout.py was not found. Run this inside lecture-40.")


def table(days, **more):
    return pa.table({"day": days, "n": list(range(len(days))), **more})


def in_folder(test):
    def check():
        with tempfile.TemporaryDirectory() as folder:
            test(Path(folder))
    return check


def ranges(folder):
    path = folder / "t.parquet"
    pq.write_table(table([3, 1, 2, 9, 7, 8]), path, row_group_size=3)
    assert layout.value_ranges(pq.read_metadata(path), "day") == \
        [(1, 3), (7, 9)], "expected (smallest, largest) of day, per group"


def skipping():
    found = layout.groups_to_read([(1, 3), (3, 6), (7, 9)], 3)
    assert found == [0, 1], "3 can be in groups 0 and 1, the edges count"
    assert layout.groups_to_read([(1, 3), (7, 9)], 5) == [], \
        "5 cannot be in any group"


def ordering(folder):
    path = folder / "t.parquet"
    days = [n * 7 % 11 for n in range(layout.ROW_GROUP + 5)]
    layout.write_sorted(table(days), "day", path)
    assert path.exists(), "the file was not written"
    assert pq.read_table(path)["day"].to_pylist() == sorted(days), \
        "the rows are not in order"
    assert pq.read_metadata(path).num_row_groups == 2, \
        "use ROW_GROUP rows in every group"


def folders(folder):
    root = folder / "lake"
    for _ in range(2):
        layout.write_partitions(table(["a", "b", "a"]), "day", root)
    assert root.exists(), "no folder was written"
    assert sorted(item.name for item in root.iterdir()) == \
        ["day=a", "day=b"], "expected one folder per value"
    assert ds.dataset(root, partitioning="hive").count_rows() == 3, \
        "a second run must replace the rows, not double them"


def together(folder):
    pq.write_table(table([1, 2]), folder / "old.parquet")
    pq.write_table(table([3], extra=["x"]), folder / "new.parquet")
    result = layout.read_together([folder / "old.parquet",
                                   folder / "new.parquet"])
    assert result is not None, "nothing was read"
    assert result.num_rows == 3, "expected the rows of both files"
    assert result["extra"].to_pylist() == [None, None, "x"], \
        "an old row must have null in the new column"


def small(folder):
    sizes = {"a": 10, "b": layout.SMALL, "c": layout.SMALL - 1}
    for name, count in sizes.items():
        (folder / name).write_bytes(b"0" * count)
    files = [folder / name for name in sizes]
    assert layout.small_files(files) == [files[0], files[2]], \
        "expected the files under SMALL bytes, exactly SMALL is fine"


CHECKS = [("value ranges", in_folder(ranges)), ("skip groups", skipping),
          ("sorted file", in_folder(ordering)),
          ("partitions", in_folder(folders)),
          ("old and new files", in_folder(together)),
          ("small files", in_folder(small))]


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
