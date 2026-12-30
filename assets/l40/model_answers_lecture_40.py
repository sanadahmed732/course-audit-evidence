"""Lecture 40 part one model answers. HELD BACK FROM LEARNERS.

    python model_answers_lecture_40.py --show
    python model_answers_lecture_40.py --apply --folder lecture-40            (all six steps)
    python model_answers_lecture_40.py --apply --folder lecture-40 --upto 3   (steps 1 to 3)

--apply types each answer under its comment, exactly as on camera.
A step that already has code under it is left alone.
"""
import argparse
from pathlib import Path

# step: (file, the comment the lines are typed under, the typed lines)
STEPS = {
    1: ('columns.py', '# one list for every column name', [
        'columns = {name: [row[name] for row in rows] for name in rows[0]}',
    ]),
    2: ('columns.py', '# keep every text once, and write its position instead', [
        'distinct = list(dict.fromkeys(values))',
        'position = {value: n for n, value in enumerate(distinct)}',
        'codes = [position[value] for value in values]',
    ]),
    3: ('columns.py', '# count neighbours that are equal', [
        'runs = [(value, len(list(group))) for value, group in groupby(values)]',
    ]),
    4: ('columns.py', '# typed table first, then compressed column chunks', [
        'table = pa.Table.from_pylist(rows, schema=schema)',
        'pq.write_table(table, path, compression="zstd", row_group_size=ROW_GROUP)',
    ]),
    5: ('columns.py', '# ask for the names, not for the whole file', [
        'table = pq.read_table(path, columns=names)',
    ]),
    6: ('columns.py', '# compare the types name by name', [
        'lost = [f.name for f in expected if actual.field(f.name).type != f.type]',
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
    parser = argparse.ArgumentParser(description="Lecture 40 part one answers")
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
