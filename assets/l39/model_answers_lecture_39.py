"""Lecture 39 part one model answers. HELD BACK FROM LEARNERS.

    python model_answers_lecture_39.py --show
    python model_answers_lecture_39.py --apply --folder lecture-39            (all six steps)
    python model_answers_lecture_39.py --apply --folder lecture-39 --upto 3   (steps 1 to 3)

--apply types each answer under its comment, exactly as on camera.
A step that already has code under it is left alone.
"""
import argparse
from pathlib import Path

# step: (file, the comment the lines are typed under, the typed lines)
STEPS = {
    1: ('ingest.py', '# keep the rows, then follow the next page', [
        'rows.extend(page["items"])',
        'cursor = page["next"]',
    ]),
    2: ('ingest.py', '# a temporary answer, and attempts are left', [
        'retry = status in RETRY_STATUS and attempt < MAX_ATTEMPTS',
    ]),
    3: ('ingest.py', '# write beside it first, then swap in one move', [
        'temporary.write_text(text, encoding="utf-8", newline="\\n")',
        'temporary.replace(path)',
    ]),
    4: ('ingest.py', '# choose the side, and keep the reasons with the row', [
        'target = quarantine if problems else clean',
        'target.append({**row, "reasons": ";".join(problems)})',
    ]),
    5: ('ingest.py', '# write it when it is new to us, or changed after our copy', [
        'newer = known is None or row["updated_at"] > known',
    ]),
    6: ('ingest.py', '# the newest time we have ever seen', [
        'new_mark = max([mark, *(row["updated_at"] for row in rows)])',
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
    parser = argparse.ArgumentParser(description="Lecture 39 part one answers")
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
