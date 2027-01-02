from pathlib import Path


def save_report(table, path):
    """Write beside the report first, then swap. A crash never leaves half a report."""
    path = Path(path)
    path.parent.mkdir(exist_ok=True)
    part = path.with_suffix(".part")
    table.to_csv(part, index=False)
    part.replace(path)
