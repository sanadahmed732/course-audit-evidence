import csv
from pathlib import Path
class Source:
    def __init__(self, name, path, separator=","):
        self.name = name
        self.path = path
        self.separator = separator
    def read(self):
        with Path(self.path).open(encoding="utf-8", newline="") as file:
            return list(csv.DictReader(file, delimiter=self.separator))
