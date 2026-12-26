"""Lecture 44 part two checker. Run inside lecture-44:

    python ../check_lecture_44_part_two.py

0 of 6 is the expected result before you type anything. It builds its own
database in a temporary folder, with the part one steps first.
"""
import os
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, os.getcwd())
try:
    import serving as s
    import warehouse as w
except ModuleNotFoundError:
    sys.exit("serving.py was not found. Run this inside lecture-44.")


def base():
    con = w.open_warehouse(os.path.join(tempfile.mkdtemp(), "check.duckdb"))
    w.load_raw(con)
    w.build_dim_customer(con)
    w.build_fact_sales(con)
    return con


def stage_check():
    n = s.stage_batch(base(), "data/sales_batch2.csv")
    assert n == 1550, f"expected 1550 rows in the batch, got {n}"


def dedupe_check():
    con = base()
    s.stage_batch(con, "data/sales_batch2.csv")
    n = s.dedupe_stage(con)
    assert n == 1530, f"expected 1530 clean rows, got {n}"


def upsert_check():
    con = base()
    s.stage_batch(con, "data/sales_batch2.csv")
    s.dedupe_stage(con)
    n = s.upsert_fact(con)
    assert n == 7500, f"expected 7500 rows in fact_sales, got {n}"


def quality_check():
    con = base()
    s.stage_batch(con, "data/sales_batch2.csv")
    s.dedupe_stage(con)
    s.upsert_fact(con)
    report = s.quality_report(con)
    expected = {"rows": 7500, "duplicate_keys": 0}
    assert report == expected, f"expected {expected}, got {report}"


def serving_check():
    con = base()
    s.stage_batch(con, "data/sales_batch2.csv")
    s.dedupe_stage(con)
    s.upsert_fact(con)
    n = s.build_serving(con)
    assert n == 15, f"expected 15 serving rows, got {n}"


def rerun_check():
    con = base()
    s.stage_batch(con, "data/sales_batch2.csv")
    s.dedupe_stage(con)
    assert s.rerun_is_safe(con) is True, "two runs must give the same answer"


CHECKS = [("stage", stage_check), ("dedupe", dedupe_check),
          ("upsert", upsert_check), ("quality", quality_check),
          ("serving", serving_check), ("rerun", rerun_check)]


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
