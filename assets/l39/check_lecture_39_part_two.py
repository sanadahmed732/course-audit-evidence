"""Lecture 39 part two checker. Run inside lecture-39:

    python ../check_lecture_39_part_two.py

0 of 6 is the expected result before you type anything.
"""
import os
import sys
from datetime import timedelta

sys.dont_write_bytecode = True
sys.path.insert(0, os.getcwd())
try:
    import guard
except ModuleNotFoundError:
    sys.exit("guard.py was not found. Run this inside lecture-39.")


def resume():
    landed, loaded = {"status": "landed"}, {"status": "loaded"}
    assert guard.first_step(landed, False) == "check", \
        "a landed batch does not need the source"
    assert guard.first_step(loaded, False) == "extract", \
        "a loaded batch is finished, ask the source again"
    assert guard.first_step(None, False) == "extract", "a new day starts fresh"
    assert guard.first_step(landed, True) == "extract", \
        "fresh must ignore the landed batch"


def columns():
    missing, extra = guard.compare_columns(set("fbdaec"), set("czwyxv"))
    assert missing == list("abdef"), "expected missing a b d e f, sorted"
    assert extra == list("vwxyz"), "expected new v w x y z, sorted"
    assert guard.compare_columns({"a"}, {"a"}) == ([], []), \
        "equal columns have no difference"


def gate():
    assert guard.too_many_rejected(100, 21) is True, "21 percent must stop"
    assert guard.too_many_rejected(100, 20) is False, "20 percent is allowed"
    assert guard.too_many_rejected(0, 0) is False, \
        "a day without changes is allowed"


def compare():
    source = {"same": 1, "changed": 2, "missing": 3}
    target = {"same": 1, "changed": 9, "extra": 4}
    assert guard.differences(source, target) == \
        ["changed", "extra", "missing"], \
        "expected changed, extra and missing, sorted"
    assert guard.differences(source, dict(source)) == [], \
        "two equal sides have no difference"


def waiting():
    days = ["01", "02", "03", "04", "05"]
    assert guard.days_to_run(days, {"01", "03"}) == ["02", "04", "05"], \
        "a hole in the middle is waiting too"
    assert guard.days_to_run(days, set(days)) == [], "nothing is waiting"


def health():
    hour = timedelta(hours=1)
    assert guard.is_healthy("success", 36 * hour, []) is True, \
        "36 hours is still allowed"
    assert guard.is_healthy("success", 37 * hour, []) is False, \
        "37 hours is too old"
    assert guard.is_healthy("failed", hour, []) is False, \
        "the last run failed"
    assert guard.is_healthy("success", hour, ["T-1"]) is False, \
        "one wrong order is enough"


CHECKS = [("resume", resume), ("contract", columns), ("quality gate", gate),
          ("reconcile", compare), ("catch up", waiting), ("health", health)]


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
