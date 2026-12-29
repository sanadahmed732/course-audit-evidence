"""Lecture 39 part one checker. Run inside lecture-39:

    python ../check_lecture_39.py

0 of 6 is the expected result before you type anything.
"""
import os
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, os.getcwd())
try:
    import ingest
except ModuleNotFoundError:
    sys.exit("ingest.py was not found. Run this inside lecture-39.")


def row(order_id="T-1", time="2026-05-01T10:00:00"):
    return {"order_id": order_id, "updated_at": time}


def retry():
    assert ingest.should_retry(503, 1) is True, "503 on attempt 1 can pass"
    assert ingest.should_retry(429, 3) is True, "429 means slow down, try again"
    assert ingest.should_retry(503, 4) is False, "attempt 4 is the last one"
    assert ingest.should_retry(404, 1) is False, "404 will never pass by itself"


def pages():
    book = {0: {"items": ["a", "b"], "next": 2}, 2: {"items": ["c"], "next": 7},
            7: {"items": [], "next": None}}
    rows, count = ingest.collect(book.__getitem__)
    assert rows == ["a", "b", "c"], "expected the rows of all the pages"
    assert count == 3, "expected three pages, the last one is empty"


def landing():
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "run_001.json"
        ingest.land(path, "first")
        assert path.exists() and path.read_text(encoding="utf-8") == "first", \
            "the raw file was not written"
        try:
            ingest.land(path, "half" + chr(0xD800))  # this write breaks midway
        except UnicodeEncodeError:
            pass
        assert path.read_text(encoding="utf-8") == "first", \
            "a broken write damaged the finished file"
        ingest.land(path, "second")
        assert [item.name for item in Path(folder).iterdir()] == [path.name], \
            "the temporary file was left behind"


def sides():
    rows = [{"n": 1}, {"n": -2}, {"n": 3}]
    clean, rejected = ingest.split(
        rows, lambda item: ["negative", "odd"] if item["n"] < 0 else [])
    assert [item["n"] for item in clean] == [1, 3], "expected 1 and 3 as clean"
    assert [item["n"] for item in rejected] == [-2], "expected -2 aside"
    assert rejected[0]["reasons"] == "negative;odd", \
        "keep every reason with the row"


def newer():
    known = "2026-05-01T10:00:00"
    assert ingest.is_newer(row(), None) is True, "a new order must be written"
    assert ingest.is_newer(row(time="2026-05-01T10:00:01"), known) is True, \
        "a later change must be written"
    assert ingest.is_newer(row(), known) is False, "the same version again"
    assert ingest.is_newer(row(time="2026-05-01T09:00:00"), known) is False, \
        "an old version must not replace a newer one"


def mark():
    old = "2026-05-01T10:00:00"
    rows = [row(time="2026-05-01T12:00:00"), row(time="2026-05-01T11:00:00")]
    assert ingest.next_mark(old, rows) == "2026-05-01T12:00:00", \
        "expected the newest time, not the last row"
    assert ingest.next_mark(old, []) == old, "no rows, no movement"
    assert ingest.next_mark(old, [row(time="2026-04-30T00:00:00")]) == old, \
        "the mark moved back"


CHECKS = [("all pages", pages), ("retry", retry), ("safe landing", landing),
          ("quarantine", sides), ("newer only", newer), ("mark", mark)]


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
