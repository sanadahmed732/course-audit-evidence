# FOR THE RECORDING ONLY. Do not give this file to learners.
# Turns stock-alert into a command, with two mistakes in it, for cues 12-P22 and 12-P23.
# It needs the requirements.txt that part one made. Screen output is ASCII only.
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "stock-alert"

CLI = '''import argparse
import sys

from stock_alert.table import low_table


def main():
    parser = argparse.ArgumentParser(prog="stock-alert", description="List the products that are running low")
    parser.add_argument("path", help="the stock file, CSV")
    parser.add_argument("--below", type=int, default=10, help="show products with fewer units than this")
    args = parser.parse_args()
    try:
        print(low_table(args.path, args.below))
    except FileNotFoundError:
        sys.exit(f"No file: {args.path}")
'''

PYPROJECT = '''[build-system]
requires = ["setuptools>=77"]
build-backend = "setuptools.build_meta"

[project]
name = "stock-alert"
version = "0.1.0"

requires-python = ">=3.14"
dependencies = ["prettytable>=3.0,<4"]

[project.scripts]
stock-alert = "stock_alert.cli:main"
'''

README = '''# Stock alert

Needs Python 3.14 and Git Bash. Run these inside this folder:

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
stock-alert data/stock.csv --below 10
```
'''

pins = PROJECT / "requirements.txt"
if not pins.exists() or "prettytable==" not in pins.read_text(encoding="utf-8"):
    print("STOPPED: stock-alert has no pinned requirements.txt. Do part one first.")
    sys.exit(1)

program = (PROJECT / "stock_alert.py").read_text(encoding="utf-8")
files = {
    "src/stock_alert/__init__.py": "",
    "src/stock_alert/table.py": program[:program.index("\n\nprint(")],
    "src/stock_alert/cli.py": CLI,
    "pyproject.toml": PYPROJECT,
    "README.md": README,
    "requirements.txt": "".join(line + "\n" for line in pins.read_text(encoding="utf-8").splitlines()

                                if line.startswith("prettytable==")),
}
for name, text in files.items():
    path = PROJECT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="ascii", newline="\n")
print("Ready to record")