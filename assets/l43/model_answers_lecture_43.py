"""Lecture 43 part one model answers. HELD BACK FROM LEARNERS.

    python model_answers_lecture_43.py --show
    python model_answers_lecture_43.py --apply --folder lecture-43            (all six steps)
    python model_answers_lecture_43.py --apply --folder lecture-43 --upto 3   (steps 1 to 3)

--apply types each answer under its comment, exactly as on camera.
A step that already has code under it is left alone.
"""
import argparse
from pathlib import Path

# step: (file, the comment the lines are typed under, the typed lines)
STEPS = {
    1: ('workers.py', '# deal the rows like cards', [
        'chunks = [rows[n::parts] for n in range(parts)]',
    ]),
    2: ('workers.py', '# keep the sum and the count, never an average', [
        'cents, orders = partial.get(row["city"], (0, 0))',
        'partial[row["city"]] = (cents + row["cents"], orders + 1)',
    ]),
    3: ('workers.py', '# add sum to sum, and count to count', [
        'final[city] = (previous[0] + cents, previous[1] + orders)',
    ]),
    4: ('workers.py', '# a hash that does not change between processes', [
        'number = zlib.crc32(key.encode("utf-8")) % parts',
    ]),
    5: ('workers.py', '# row number n decides which piece it goes to', [
        'salted = f"{key}#{n % spread}" if key in heavy else key',
    ]),
    6: ('workers.py', '# only these run again', [
        'lost = [task for task in tasks if task not in done]',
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
    parser = argparse.ArgumentParser(description="Lecture 43 part one answers")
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
