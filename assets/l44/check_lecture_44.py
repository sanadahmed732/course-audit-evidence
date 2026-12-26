"""Lecture 44 part one checker. Run inside lecture-44:

    python ../check_lecture_44.py

0 of 6 is the expected result before you type anything.
"""
import os
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, os.getcwd())
try:
    import warehouse as w
except ModuleNotFoundError:
    sys.exit("warehouse.py was not found. Run this inside lecture-44.")


def fresh():
    return os.path.join(tempfile.mkdtemp(), "check.duckdb")


def open_check():
    path = fresh()
    con = w.open_warehouse(path)
    assert con is not None, "nothing was returned"
    con.execute("CREATE TABLE probe (x INTEGER)")
    con.execute("INSERT INTO probe VALUES (42)")
    assert con.execute("SELECT x FROM probe").fetchall() == [(42,)], \
        "expected one row with 42"
    con.close()
    assert os.path.exists(path), "the database file was not created"


def raw_check():
    n = w.load_raw(w.open_warehouse(fresh()))
    assert n == 6000, f"expected 6000 rows in raw_sales, got {n}"


def dimension_check():
    con = w.open_warehouse(fresh())
    n = w.build_dim_customer(con)
    assert n == 200, f"expected 200 customers, got {n}"
    try:
        con.execute("INSERT INTO dim_customer VALUES ('C001', 'East', 'Retail')")
    except Exception:
        return
    raise AssertionError("customer_id must be a primary key")


def fact_check():
    con = w.open_warehouse(fresh())
    w.load_raw(con)
    w.build_dim_customer(con)
    n = w.build_fact_sales(con)
    assert n == 6000, f"expected 6000 rows in fact_sales, got {n}"


def reconcile_check():
    con = w.open_warehouse(fresh())
    w.load_raw(con)
    w.build_dim_customer(con)
    w.build_fact_sales(con)
    assert w.reconcile(con) is True, "the two sums must be equal"
    con.execute("DELETE FROM fact_sales WHERE order_line_id = (SELECT MIN(order_line_id) FROM fact_sales)")
    assert w.reconcile(con) is False, "a missing row must make the two sums differ"


def rollback_check():
    con = w.open_warehouse(fresh())
    w.load_raw(con)
    w.build_dim_customer(con)
    n = w.rollback_demo(con)
    assert n == 200, f"expected 200 after the rollback, got {n}"


CHECKS = [("open", open_check), ("raw", raw_check),
          ("dimension", dimension_check), ("fact", fact_check),
          ("reconcile", reconcile_check), ("rollback", rollback_check)]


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
