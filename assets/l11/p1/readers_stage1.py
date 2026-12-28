from pathlib import Path

def read_all(path: str) -> list[str]:
    with Path(path).open(encoding="utf-8") as file:
