"""Lecture 38 part two model answers. HELD BACK FROM LEARNERS.

    python model_answers_lecture_38_part_two.py --show
    python model_answers_lecture_38_part_two.py --apply --folder lecture-38            (all six steps)
    python model_answers_lecture_38_part_two.py --apply --folder lecture-38 --upto 3   (steps 1 to 3)
    python model_answers_lecture_38_part_two.py --fix --folder lecture-38              (amounts.py)

--apply types each answer under its comment, exactly as on camera.
A step that already has code under it is left alone.
"""
import argparse
from pathlib import Path

# step: (file, the comment the lines are typed under, the typed lines)
STEPS = {
    1: ('investigate.py', '# the newest success before the failure', [
        'good = [run for run in before if run["status"] == "success"]',
        'latest = max(good, key=lambda run: run["started_at"], default=None)',
    ]),
    2: ('investigate.py', '# keep only the facts that differ', [
        'changed = {name: (good[name], bad[name]) for name in WATCHED if good[name] != bad[name]}',
    ]),
    3: ('investigate.py', '# line 1 is the header, so the data starts at line 2', [
        'bad = [n for n, row in enumerate(rows, start=2) if fails(convert, row["amount"])]',
    ]),
    4: ('investigate.py', '# add the readers we have not met before', [
        'new = [t for t in children.get(current, []) if t not in affected]',
        'affected.extend(new)',
        'queue.extend(new)',
    ]),
    5: ('investigate.py', '# start again from the step that failed', [
        'start = steps.index(failed_step)',
        'plan = steps[start:]',
    ]),
    6: ('investigate.py', '# how long has this run been silent?', [
        'silent = now - run["heartbeat"]',
        'hung = run["status"] == "running" and silent > MAX_SILENCE',
    ]),
}
# The repair of the pipeline itself. It is not one of the six checks.
FIX = ('amounts.py', '# remove the thousands separator first', [
        'text = text.replace(",", "")',
    ])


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
    parser = argparse.ArgumentParser(description="Lecture 38 part two answers")
    parser.add_argument("--show", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--fix", action="store_true")
    parser.add_argument("--folder", default=".")
    parser.add_argument("--upto", type=int, choices=range(1, 7), default=6)
    options = parser.parse_args()
    if options.fix:
        print(f"Applied fix: {type_answer(options.folder, FIX)}")
        return
    if options.apply:
        print(f"Applied steps: {apply(options.folder, options.upto)}")
        return
    for step, (name, marker, typed) in STEPS.items():
        print(f"step {step}, {name}", marker, *typed, sep="\n")


if __name__ == "__main__":
    main()
