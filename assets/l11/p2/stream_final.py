import csv
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import TextIO


def read_rows(path: str) -> Iterator[dict]:
    with Path(path).open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            yield row


@contextmanager
def open_report(path: str) -> Iterator[TextIO]:
    part = Path(f"{path}.part")
    file = part.open("w", encoding="utf-8", newline="")
    try:
        yield file
    finally:
        file.close()
    part.replace(path)
