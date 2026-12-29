"""Lecture 42 part two model answers. HELD BACK FROM LEARNERS.

    python model_answers_lecture_42_part_two.py --show
    python model_answers_lecture_42_part_two.py --apply --folder lecture-42            (all six steps)
    python model_answers_lecture_42_part_two.py --apply --folder lecture-42 --upto 3   (steps 1 to 3)

--apply types each answer under its comment, exactly as on camera.
A step that already has code under it is left alone.
"""
import argparse
from pathlib import Path

# step: (file, the comment the lines are typed under, the typed lines)
STEPS = {
    1: ('tables.py', '# only when the name still points to the file we started from', [
        'query = "UPDATE tables SET location = ? WHERE name = ? AND location = ?"',
        'swapped = db.execute(query, (new, name, old)).rowcount == 1',
    ]),
    2: ('tables.py', '# ask the catalog, never build the path yourself', [
        'table = catalog.load_table(name)',
        'table.overwrite(rows)',
    ]),
    3: ('tables.py', '# a change of the metadata only', [
        'change = table.update_schema()',
        'change.add_column(name, StringType())',
        'change.commit()',
    ]),
    4: ('tables.py', '# the history gives the id, the scan takes it', [
        'entry = table.history()[position]',
        'old = table.scan(snapshot_id=entry.snapshot_id).to_arrow()',
    ]),
    5: ('tables.py', '# a commit without any data', [
        'change = table.transaction()',
        'change.set_properties(owner=owner)',
        'change.commit_transaction()',
    ]),
    6: ('tables.py', '# two tables, two formats, one question', [
        'total = "SELECT sum(amount) FROM silver WHERE status <> \'cancelled\'"',
        'query = f"SELECT ({total}) - (SELECT sum(sales) FROM gold)"',
        'gap = duckdb.sql(query).fetchall()[0][0]',
    ]),
}


def type_answer(folder, answer):
    """Insert the lines of one answer. Returns False when already there."""
    name, marker, typed = answer
    path = Path(folder) / name
    lines = path.read_text(encoding="utf-8").splitlines()
    at = [line.strip() for line in lines].index(marker)
    if lines[at + 1].strip() == typed[0]:
        return False
    indent = lines[at][:len(lines[at]) - len(lines[at].lstrip())]
    lines[at + 1:at + 1] = [indent + text for text in typed]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return True


def apply(folder, upto=6):
    return [step for step in range(1, upto + 1)
            if type_answer(folder, STEPS[step])]


def main():
    parser = argparse.ArgumentParser(description="Lecture 42 part two answers")
    parser.add_argument("--show", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--folder", default=".")
    parser.add_argument("--upto", type=int, choices=range(1, 7), default=6)
    options = parser.parse_args()
    if options.apply:
        print(f"Applied steps: {apply(options.folder, options.upto)}")
        return
    for step, (name, marker, typed) in STEPS.items():
        print(f"step {step}, {name}", marker, *typed, sep="\n")


if __name__ == "__main__":
    main()
