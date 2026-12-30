"""Lecture 40 part two model answers. HELD BACK FROM LEARNERS.

    python model_answers_lecture_40_part_two.py --show
    python model_answers_lecture_40_part_two.py --apply --folder lecture-40            (all six steps)
    python model_answers_lecture_40_part_two.py --apply --folder lecture-40 --upto 3   (steps 1 to 3)

--apply types each answer under its comment, exactly as on camera.
A step that already has code under it is left alone.
"""
import argparse
from pathlib import Path

# step: (file, the comment the lines are typed under, the typed lines)
STEPS = {
    1: ('layout.py', '# the footer already knows, no data is read', [
        'at = meta.schema.names.index(column)',
        'stats = [meta.row_group(n).column(at).statistics for n in range(meta.num_row_groups)]',
        'ranges = [(s.min, s.max) for s in stats]',
    ]),
    2: ('layout.py', '# skip a group when the value is outside its range', [
        'keep = [n for n, (low, high) in enumerate(ranges) if low <= wanted <= high]',
    ]),
    3: ('layout.py', '# equal values become neighbours', [
        'ordered = table.sort_by(column)',
        'pq.write_table(ordered, path, compression="zstd", row_group_size=ROW_GROUP)',
    ]),
    4: ('layout.py', '# the folder name carries the value', [
        'mode = "delete_matching"',
        'pq.write_to_dataset(table, root, [column], existing_data_behavior=mode)',
    ]),
    5: ('layout.py', '# a column that an old file does not have becomes null there', [
        'tables = [pq.read_table(file) for file in files]',
        'table = pa.concat_tables(tables, promote_options="default")',
    ]),
    6: ('layout.py', '# look at the size on disk', [
        'small = [file for file in files if file.stat().st_size < SMALL]',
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
    parser = argparse.ArgumentParser(description="Lecture 40 part two answers")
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
