"""Lecture 38 part two checker. Run inside lecture-38:

    python ../check_lecture_38_part_two.py

0 of 6 is the expected result before you type anything.
"""
import os
import sys
from datetime import datetime, timedelta

sys.dont_write_bytecode = True
sys.path.insert(0, os.getcwd())
try:
    import investigate
except ModuleNotFoundError:
    sys.exit("investigate.py was not found. Run this inside lecture-38.")


def run(run_id, hour, status="success", table="t"):
    return {"run_id": run_id, "table": table, "status": status,
            "started_at": f"2026-05-01T{hour:02}:00:00"}


def good_run():
    bad = run("bad", 6, "failed")
    runs = [run("newest", 4), run("old", 1), run("broken", 5, "failed"),
            run("other", 5, table="x"), bad, run("after", 7)]
    assert investigate.last_good_run(runs, bad) == runs[0], \
        "expected the newest success before the failure, for the same table"
    assert investigate.last_good_run([bad], bad) is None, \
        "a table that never worked has no good run"


def difference():
    good = {"code_version": "1", "export_version": 4, "columns": 3, "rows": 9,
            "run_id": "a"}
    bad = {**good, "export_version": 5, "run_id": "b"}
    assert investigate.what_changed(good, bad) == {"export_version": (4, 5)}, \
        "expected only export_version, as (old, new)"
    assert investigate.what_changed(good, good) == {}, \
        "two equal runs have no difference"


def lines():
    rows = [{"amount": "1"}, {"amount": "x"}, {"amount": "3"}, {"amount": ""}]
    assert investigate.bad_lines(rows, int) == [3, 5], \
        "expected file lines 3 and 5 (the header is line 1)"
    assert investigate.bad_lines(rows[:1], int) == [], \
        "a good row was reported"


def readers():
    graph = {"a": ["b", "c"], "b": ["d"], "c": ["d", "e"], "e": ["a2"],
             "z": ["y"]}
    assert investigate.affected_tables(graph, "a") == \
        ["b", "c", "d", "e", "a2"], "every reader once, near ones first"
    assert investigate.affected_tables(graph, "d") == [], \
        "a table without readers affects nobody"


def rerun():
    steps = ["one", "two", "three"]
    assert investigate.steps_to_rerun(steps, "two") == ["two", "three"], \
        "start with the failed step itself"
    assert investigate.steps_to_rerun(steps, "one") == steps, \
        "a failure in the first step needs all the steps"


def silent():
    now = datetime(2026, 5, 1, 6)

    def beat(minutes, status="running"):
        return {"status": status, "heartbeat": now - timedelta(minutes=minutes)}

    assert investigate.is_hung(beat(31), now) is True, \
        "31 silent minutes is too long"
    assert investigate.is_hung(beat(30), now) is False, \
        "exactly 30 minutes is allowed"
    assert investigate.is_hung(beat(500, "failed"), now) is False, \
        "a run that ended is not hung"


CHECKS = [("last good run", good_run), ("what changed", difference),
          ("bad lines", lines), ("affected tables", readers),
          ("rerun plan", rerun), ("hung run", silent)]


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
