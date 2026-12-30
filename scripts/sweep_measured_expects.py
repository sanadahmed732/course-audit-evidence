"""Find expectLines a film can never satisfy twice: declarations that contain a number the
program computes at run time.

A page-expect line is compared against what the page shows. If the line carries a measured
value - a wall-clock duration, an uptime, an age computed from the data, a byte size a tool
prints, a percentage derived from those - then it is true on the machine that wrote it and
false everywhere else, and the take dies at that page with a verdict that reads like the
film's fault.

    python3 sweep_measured_expects.py BEATSET.json [BEATSET.json ...]

Prints one block per file, always: a file with no findings prints "0 flagged" so that
"nobody swept it" and "nothing in it" never look the same in a summary.

Exit code 0 when nothing is flagged, 1 when anything is.

WHAT IT CANNOT DECIDE. Whether a number is measured or fixed. "274B" is computed by the
build from a file the film types - same number every time - and cutting it throws away a
real check. "456MB" is the size of an image pulled from a registry and can move. The tool
flags both and says so; a person reads the beat's command and decides. The rule that settles
it: does the input vary between machines? A program doing arithmetic does not make a value
volatile.

THE REPAIR IS A CUT, NOT A DELETION. The page keeps its number - the learner needs to see a
real one. The declaration stops at the stable prefix:

    "orders.parquet :   3.58 MB,  20% of the CSV"   ->   "orders.parquet :"

Written after P16_C3 of lecture 43 declared "4 worker(s): 0.13 seconds" while compare.py's
own docstring says "The seconds depend on your computer", and the take died at beat 49 of 87
having printed 0.29.
"""
import json
import re
import sys

# A number attached to a unit, a percentage, a machine-specific count, or a speedup claim.
RUNTIME = re.compile(
    r"(\b\d+(?:\.\d+)?\s*(?:seconds?|secs?|sec|ms|milliseconds|minutes?|mins?|hours?|hrs?"
    r"|days?|MB|GB|KB|bytes|B|rows/s|ops/s)\b)"
    r"|(\d+(?:\.\d+)?\s*%)"
    r"|(Processors on this computer)"
    r"|(\d+\s*(?:x|times)\s+(?:faster|slower))",
    re.I,
)
# Source text and config that happen to contain numbers: versions, operators, literals.
SOURCEY = re.compile(
    r"(=|>=|<=|\{|\}|\[|\]|version|requires-python|dependencies|prettytable|import |def |print\()"
)

# Error text whose wording belongs to the operating system, not to the lecture. `[Errno 2] ... No
# such file or directory` is the POSIX form; the same failure on Windows reads `[WinError 3] ...
# The system cannot find the path specified`. A scan runs on one machine and the film on another,
# so an expectation copied from a scan carries the scanner's OS into the beatset.
#
# GNU userland tools are the exception: Git Bash on Windows ships the same `ls` and `head`, so
# "ls: cannot access 'x': No such file or directory" is stable. The wording is unstable where a
# language runtime or the OS itself writes it - pyarrow, Python, errno, WinError.
PLATFORM = re.compile(r"(\[Errno\s*\d+\]|\[errno\s*\d+\]|WinError|Windows error|OSError|strerror)", re.I)


def flagged(beatset):
    out = []
    for beat in beatset.get("beats", []):
        for line in beat.get("expectLines") or []:
            if RUNTIME.search(line) and not SOURCEY.search(line):
                out.append((beat.get("id"), "measured", line))
            elif PLATFORM.search(line):
                out.append((beat.get("id"), "platform", line))
    return out


def main(paths):
    total = 0
    for path in paths:
        with open(path, encoding="utf-8") as fh:
            beatset = json.load(fh)
        hits = flagged(beatset)
        total += len(hits)
        print("== %s  lecture=%s  beats=%d  %d flagged"
              % (path, beatset.get("lecture"), len(beatset.get("beats", [])), len(hits)))
        for beat_id, kind, line in hits:
            print("   %-12s %-8s %r" % (beat_id, kind, line))
    print("\n%d line(s) flagged in %d file(s). Each one needs a person to read its beat's "
          "command: a measured value is a cut, a fixed value is a check worth keeping."
          % (total, len(paths)))
    return 0 if total == 0 else 1


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
