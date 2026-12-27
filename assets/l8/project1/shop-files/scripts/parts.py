from pathlib import Path
for path in sorted(Path("data").glob("*.csv")):
    print(path.name, path.stem, path.suffix, path.parent)
