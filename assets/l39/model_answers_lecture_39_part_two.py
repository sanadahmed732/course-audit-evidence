"""Lecture 39 part two model answers. HELD BACK FROM LEARNERS.

    python model_answers_lecture_39_part_two.py --show
    python model_answers_lecture_39_part_two.py --apply --folder lecture-39            (all six steps)
    python model_answers_lecture_39_part_two.py --apply --folder lecture-39 --upto 3   (steps 1 to 3)

--apply types each answer under its comment, exactly as on camera.
A step that already has code under it is left alone.
"""
import argparse
from pathlib import Path

# step: (file, the comment the lines are typed under, the typed lines)
STEPS = {
    1: ('guard.py', '# was this day landed before, and never loaded?', [
        'landed = batch is not None and batch["status"] == "landed"',
        'first = "check" if landed and not fresh else "extract"',
    ]),
    2: ('guard.py', '# look in both directions', [
        'missing = sorted(agreed - arrived)',
        'extra = sorted(arrived - agreed)',
    ]),
    3: ('guard.py', '# an empty batch is fine, a mostly bad batch is not', [
        'share = rejected / total if total else 0',
        'too_many = share > MAX_REJECT_SHARE',
    ]),
    4: ('guard.py', '# look at the keys of both sides together', [
        'keys = source.keys() | target.keys()',
        'wrong = sorted(k for k in keys if source.get(k) != target.get(k))',
    ]),
    5: ('guard.py', '# a failed day is still waiting', [
        'todo = [day for day in calendar if day not in finished]',
    ]),
    6: ('guard.py', '# three questions, one answer', [
        'fresh = age <= MAX_AGE',
        'healthy = fresh and status == "success" and not wrong',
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
    parser = argparse.ArgumentParser(description="Lecture 39 part two answers")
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
