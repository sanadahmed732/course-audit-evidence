from collections.abc import Iterator
from pathlib import Path

def read_all(path: str) -> list[str]:
    with Path(path).open(encoding="utf-8") as file:
        return [line.rstrip("\n") for line in file]

def read_lines(path: str) -> Iterator[str]:
    with Path(path).open(encoding="utf-8") as file:
        for line in file:
            yield line.rstrip("\n")
