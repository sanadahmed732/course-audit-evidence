"""Lecture 37 part one model answers. HELD BACK FROM LEARNERS.

    python model_answers_lecture_37.py --show
    python model_answers_lecture_37.py --apply --folder lecture-37            (all six steps)
    python model_answers_lecture_37.py --apply --folder lecture-37 --upto 3   (steps 1 to 3)

--apply types each answer under its comment, exactly as on camera.
A step that already has code under it is left alone.
"""
import argparse
from pathlib import Path

TARGET = "quality.py"
# step: the comment the lines are typed under
MARKERS = {
    1: '# list the required columns the file does not have',
    2: '# report every required value that is empty',
    3: '# reject anything that is not a whole number above zero',
    4: '# count every order id, keep the repeated ones',
    5: '# is this customer in the customers list?',
    6: '# stop when the file is empty or too many rows are bad',
}
# (indent inside the function body, text typed)
STEPS = {
    1: [
        (0, 'missing = [name for name in REQUIRED_COLUMNS if name not in header]'),
    ],
    2: [
        (0, 'for name in REQUIRED_VALUES:'),
        (4, 'if row[name].strip() == "":'),
        (8, 'problems.append(f"missing_{name}")'),
    ],
    3: [
        (0, 'quantity = to_int(row["quantity"])'),
        (0, 'if quantity is None or quantity <= 0:'),
        (4, 'problems.append("invalid_quantity")'),
    ],
    4: [
        (0, 'counts = Counter(row["order_id"] for row in rows if row["order_id"])'),
        (0, 'duplicates = {key for key, times in counts.items() if times > 1}'),
    ],
    5: [
        (0, 'if row["customer_id"] and row["customer_id"] not in customer_ids:'),
        (4, 'problems.append("unknown_customer")'),
    ],
    6: [
        (0, 'if total == 0 or rejected / total > MAX_REJECT_RATE:'),
        (4, 'decision = "STOP"'),
    ],
}


def apply(folder, upto=6):
    path = Path(folder) / TARGET
    lines = path.read_text(encoding="utf-8").splitlines()
    applied = []
    for step in range(1, upto + 1):
        at = lines.index("    " + MARKERS[step]) + 1
        if not lines[at].startswith("    return"):
            continue
        lines[at:at] = [" " * (4 + indent) + text for indent, text in STEPS[step]]
        applied.append(step)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return applied


def main():
    parser = argparse.ArgumentParser(description="Lecture 37 part one answers")
    parser.add_argument("--show", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--folder", default=".")
    parser.add_argument("--upto", type=int, choices=range(1, 7), default=6)
    options = parser.parse_args()
    if options.apply:
        print(f"Applied steps: {apply(options.folder, options.upto)}")
        return
    for step, lines in STEPS.items():
        print(MARKERS[step])
        for indent, text in lines:
            print(" " * indent + text)


if __name__ == "__main__":
    main()
