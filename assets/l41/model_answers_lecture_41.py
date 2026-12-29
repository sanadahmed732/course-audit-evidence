"""Lecture 41 part one model answers. HELD BACK FROM LEARNERS.

    python model_answers_lecture_41.py --show
    python model_answers_lecture_41.py --apply --folder lecture-41            (all six steps)
    python model_answers_lecture_41.py --apply --folder lecture-41 --upto 3   (steps 1 to 3)

--apply types each answer under its comment, exactly as on camera.
A step that already has code under it is left alone.
"""
import argparse
from pathlib import Path

# step: (file, the comment the lines are typed under, the typed lines)
STEPS = {
    1: ('objects.py', '# the first slash after the bucket ends its name', [
        'bucket, _, key = uri.removeprefix("s3://").partition("/")',
    ]),
    2: ('objects.py', '# source, table, day, then the file itself', [
        'key = f"raw/{source}/{table}/ingest_date={day}/{name}"',
    ]),
    3: ('objects.py', '# a raw object is written one time only', [
        'created = store.put(bucket, key, data, only_if_new=True)',
    ]),
    4: ('objects.py', '# compare the fingerprint, not the name and not the size', [
        'same = hashlib.sha256(data).hexdigest() == facts["sha256"]',
    ]),
    5: ('objects.py', '# cut the prefix, then keep the part before the next slash', [
        'rests = [key.removeprefix(prefix) for key in keys if key.startswith(prefix)]',
        'names = sorted({rest.split("/")[0] for rest in rests if "/" in rest})',
    ]),
    6: ('objects.py', '# copy first, then compare both fingerprints', [
        'store.copy(bucket, old, new)',
        'before, after = store.head(bucket, old), store.head(bucket, new)',
        'moved = before["sha256"] == after["sha256"]',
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
    parser = argparse.ArgumentParser(description="Lecture 41 part one answers")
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
