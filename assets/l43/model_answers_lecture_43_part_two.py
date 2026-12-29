"""Lecture 43 part two model answers. HELD BACK FROM LEARNERS.

    python model_answers_lecture_43_part_two.py --show
    python model_answers_lecture_43_part_two.py --apply --folder lecture-43            (all six steps)
    python model_answers_lecture_43_part_two.py --apply --folder lecture-43 --upto 3   (steps 1 to 3)

--apply types each answer under its comment, exactly as on camera.
A step that already has code under it is left alone.
"""
import argparse
from pathlib import Path

# step: (file, the comment the lines are typed under, the typed lines)
STEPS = {
    1: ('stream.py', '# start at our offset, and take only a few', [
        'batch = log[offset:offset + limit]',
    ]),
    2: ('stream.py', '# do the work first, then move the bookmark', [
        'process(batch)',
        'commit(offset + len(batch))',
    ]),
    3: ('stream.py', '# the event id decides, not its place in the log', [
        'fresh = [event for event in batch if event["event_id"] not in seen]',
    ]),
    4: ('stream.py', '# cut time into equal pieces', [
        'start = minute - minute % size',
    ]),
    5: ('stream.py', '# wait a little behind the newest event we saw', [
        'watermark = newest - allowed',
        'closed = [start for start in windows if start + size <= watermark]',
    ]),
    6: ('stream.py', '# every partition has exactly one reader in a group', [
        'mine = [p for p in partitions if p % members == index]',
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
    parser = argparse.ArgumentParser(description="Lecture 43 part two answers")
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
