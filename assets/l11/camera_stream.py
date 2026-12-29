# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts a stream.py with two mistakes in big-day, for cues 11-P18 and 11-P19.
# Screen output is ASCII only.
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "big-day"
CODE = '''# Two tools for a very large day: read it row by row, and write a report safely.
import csv
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import TextIO


def read_rows(path: str) -> Iterator[dict]:
    with Path(path).open(encoding="utf-8", newline="") as file:
        for row in list(csv.DictReader(file)):
            yield row


@contextmanager
def open_report(path: str) -> Iterator[TextIO]:
    part = Path(f"{path}.part")
    file = part.open("w", encoding="utf-8", newline="")
    yield file
    file.close()
    part.replace(path)
'''

if not (PROJECT / "README.md").exists():
    print("STOPPED: big-day is not here. Run start_stream.py first.")
    sys.exit(1)

(PROJECT / "stream.py").write_text(CODE, encoding="ascii", newline="\n")
print("Ready to record")