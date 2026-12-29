"""Lecture 37 part two checker. Run inside lecture-37:

    python ../check_lecture_37_part_two.py

0 of 6 is the expected result before you type anything.
"""
import os
import sys
from datetime import datetime, timedelta

sys.dont_write_bytecode = True
sys.path.insert(0, os.getcwd())
try:
    import reconcile
except ModuleNotFoundError:
    sys.exit("reconcile.py was not found. Run this inside lecture-37.")


def item(cents, status="paid"):
    return {"customer_id": "K-1", "status": status, "amount_cents": cents}


def count():
    assert reconcile.count_gap(50, 4, 46) == 0, "50 = 4 + 46 is balanced"
    assert reconcile.count_gap(50, 4, 44) == 2, "two rows disappeared"
    assert reconcile.count_gap(50, 4, 47) == -1, "one row too many is -1"


def total():
    assert reconcile.amount_gap({"a": item(500), "b": item(250)},
                                {"a": item(500), "b": item(200)}) == 50, \
        "expected a gap of 50 cents"
    assert reconcile.amount_gap({"a": item(500)}, {"a": item(500)}) == 0, \
        "equal totals must give 0"


def keys():
    result = reconcile.key_differences(
        {"c": item(1), "a": item(1), "b": item(1)},
        {"b": item(1), "z": item(1)})
    assert result == (["a", "c"], ["z"]), \
        "expected missing a, c and extra z, both sorted"


def values():
    result = reconcile.value_differences(
        {"b": item(1), "a": item(9), "c": item(5, "new"), "d": item(7)},
        {"b": item(1), "a": item(8), "c": item(5), "e": item(7)})
    assert result == ["a", "c"], \
        "compare every value, only for keys on both sides, sorted"


def cutoff():
    line = datetime(2026, 5, 2, 1)
    moments = {"before": line - timedelta(minutes=1), "at": line,
               "after": line + timedelta(minutes=1)}
    assert reconcile.late_keys(moments, line) == {"after"}, \
        "only a change after the cutoff is late"


def fresh():
    now = datetime(2026, 5, 2, 6)
    assert reconcile.freshness(now - timedelta(hours=27), now) == "STALE", \
        "27 hours is older than allowed"
    assert reconcile.freshness(None, now) == "STALE", \
        "a table that was never loaded is stale"
    assert reconcile.freshness(now - timedelta(hours=26), now) == "FRESH", \
        "exactly 26 hours is allowed"


CHECKS = [("row count", count), ("control total", total),
          ("key differences", keys), ("value differences", values),
          ("cutoff", cutoff), ("freshness", fresh)]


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
