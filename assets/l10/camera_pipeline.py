# Writes the near-finished pipeline.py for the camera page of lecture ten.
# It runs off camera. Two things are left wrong on purpose: the settings are not
# frozen, and the token shows in print(). The page fixes both on camera.
# Screen output is ASCII only.
import sys
from pathlib import Path

PIPELINE = '''import csv
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Source:
    name: str
    path: str
    separator: str = ","

    def read(self):
        with Path(self.path).open(encoding="utf-8", newline="") as file:
            return list(csv.DictReader(file, delimiter=self.separator))


# The settings of the day.
@dataclass
class PipelineConfig:
    name: str
    sources: list
    token: str
    max_quantity: int = 100

    def __post_init__(self):
        if self.max_quantity < 1:
            raise ValueError(f"max_quantity must be 1 or more, not {self.max_quantity}")
'''

here = Path.cwd()
if not (here / "run_day.py").exists():
    print("STOPPED: run this inside shop-day. There is no run_day.py here.")
    sys.exit(1)
target = here / "pipeline.py"
target.write_text(PIPELINE, encoding="ascii", newline="\n")
lines = PIPELINE.rstrip("\n").split("\n")
print("Wrote : pipeline.py")
print("Lines : " + str(len(lines)))
print("Ready to record")
