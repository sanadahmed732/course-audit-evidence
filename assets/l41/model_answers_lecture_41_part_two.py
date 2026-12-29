"""Lecture 41 part two model answers. HELD BACK FROM LEARNERS.

    python model_answers_lecture_41_part_two.py --show
    python model_answers_lecture_41_part_two.py --apply --folder lecture-41            (all six steps)
    python model_answers_lecture_41_part_two.py --apply --folder lecture-41 --upto 3   (steps 1 to 3)

--apply types each answer under its comment, exactly as on camera.
A step that already has code under it is left alone.
"""
import argparse
from pathlib import Path

# step: (file, the comment the lines are typed under, the typed lines)
STEPS = {
    1: ('zones.py', '# one rule must match both the action and the start of the key', [
        'matches = [r for r in rules if action in r["actions"] and key.startswith(r["prefix"])]',
        'allowed = len(matches) > 0',
    ]),
    2: ('zones.py', '# the marker is the last thing a day sends', [
        'done = [key for key in keys if key.startswith(start) and key.endswith(end)]',
        'ready = sorted(key[len(start):-len(end)] for key in done)',
    ]),
    3: ('zones.py', '# one small object decides what readers see', [
        'body = json.dumps({"files": files}).encode("utf-8")',
        'store.put(bucket, pointer_key, body)',
    ]),
    4: ('zones.py', '# a table without an owner is the start of a swamp', [
        'unknown = sorted(set(tables) - catalog.keys())',
    ]),
    5: ('zones.py', '# right place, old enough, and nobody reads it now', [
        'mine = [item for item in items if item["key"].startswith(rule["prefix"])]',
        'old = [item["key"] for item in mine if item["age_days"] > rule["days"]]',
        'expired = [key for key in old if key not in in_use]',
    ]),
    6: ('zones.py', '# the space you keep, and the number of times you ask', [
        'storage = gigabytes * price["gb_month"]',
        'requests = reads / 1000 * price["per_1000_reads"]',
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
    parser = argparse.ArgumentParser(description="Lecture 41 part two answers")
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
