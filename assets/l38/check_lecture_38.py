"""Lecture 38 part one checker. Run inside lecture-38:

    python ../check_lecture_38.py

0 of 6 is the expected result before you type anything.
"""
import os
import sys
import traceback

sys.dont_write_bytecode = True
sys.path.insert(0, os.getcwd())
try:
    import diagnose
except ModuleNotFoundError:
    sys.exit("diagnose.py was not found. Run this inside lecture-38.")


def event(time, step="load", level="INFO", name="started", run_id="A"):
    return {"time": f"2026-05-01T{time}", "run_id": run_id, "step": step,
            "level": level, "event": name, "message": "", "trace": ""}


def one_run():
    events = [event("01:00:00"), event("01:00:01", run_id="A-2"),
              event("01:00:02")]
    assert diagnose.events_of_run(events, "A") == [events[0], events[2]], \
        "expected the two events of run A, and not those of A-2"
    assert diagnose.events_of_run(events, "Z") == [], \
        "an unknown run has no events"


def earliest():
    late = event("01:00:09", level="ERROR")
    early = event("01:00:03", level="ERROR")
    warning = event("01:00:01", level="WARNING")
    assert diagnose.first_error([late, warning, early]) == early, \
        "compare the times, and ignore warnings"
    assert diagnose.first_error([warning]) is None, \
        "a run without errors must give None"


def unfinished():
    events = [event("01:00:01", "extract"),
              event("01:00:02", "extract", name="finished"),
              event("01:00:03", "load"),
              event("01:00:04", "load", "ERROR", "failed"),
              event("01:00:05", "report")]
    assert diagnose.unfinished_steps(events) == ["load", "report"], \
        "expected load (failed) and report (no end at all)"
    assert diagnose.unfinished_steps(events[:2]) == [], \
        "a finished step was reported"


def original():
    try:
        try:
            int("seven")
        except ValueError as error:
            raise RuntimeError("wrapper: KeyError: not me") from error
    except RuntimeError:
        trace = traceback.format_exc()
    root = diagnose.root_exception(trace)
    assert str(root).startswith("ValueError: invalid literal"), \
        "expected the original ValueError, not the wrapper"
    assert diagnose.root_exception("killed") is None, \
        "text without an exception must give None"


def kind():
    assert diagnose.classify("TimeoutError: no answer") == "TRANSIENT", \
        "a timeout can pass later"
    assert diagnose.classify("ValueError: TimeoutError in text") == \
        "PERMANENT", "judge by the name, not by the message"
    assert diagnose.classify("http.client.ConnectionError: x") == \
        "TRANSIENT", "drop the module name before comparing"
    assert diagnose.classify(None) == "UNKNOWN", "no evidence means UNKNOWN"


def same_failure():
    first = diagnose.make_fingerprint("ValueError: bad value 'x-1' in row 7")
    second = diagnose.make_fingerprint("ValueError: bad value 'yy' in row 912")
    other = diagnose.make_fingerprint("ValueError: bad date 'yy' in row 912")
    assert first == second, "only the values differ, the failure is the same"
    assert first != other, "different messages must stay different"
    assert "ValueError" in str(first), "keep the exception name"


CHECKS = [("one run", one_run), ("first error", earliest),
          ("unfinished steps", unfinished), ("root exception", original),
          ("transient or permanent", kind), ("fingerprint", same_failure)]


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
