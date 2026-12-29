"""Lecture 42 part one model answers. HELD BACK FROM LEARNERS.

    python model_answers_lecture_42.py --show
    python model_answers_lecture_42.py --apply --folder lecture-42            (all six steps)
    python model_answers_lecture_42.py --apply --folder lecture-42 --upto 3   (steps 1 to 3)

--apply types each answer under its comment, exactly as on camera.
A step that already has code under it is left alone.
"""
import argparse
from pathlib import Path

# step: (file, the comment the lines are typed under, the typed lines)
STEPS = {
    1: ('medallion.py', '# the text itself, its file, and its line in that file', [
        'lines = enumerate(rows, start=1)',
        'bronze = [{"payload": json.dumps(row), "source_file": source_file, "line": n} for n, row in lines]',
    ]),
    2: ('medallion.py', '# new files first, then one new line in the log', [
        'write_deltalake(path, table, mode="append")',
    ]),
    3: ('medallion.py', '# number the versions of each order, keep number one', [
        'order = "PARTITION BY order_id ORDER BY updated_at DESC, line DESC"',
        'query = f"SELECT * FROM rows QUALIFY row_number() OVER ({order}) = 1"',
        'latest = duckdb.sql(query).to_arrow_table()',
    ]),
    4: ('medallion.py', '# match by order, and never let an old version win', [
        'plan = DeltaTable(path).merge(rows, "new.order_id = old.order_id", "new", "old")',
        'plan = plan.when_matched_update_all("new.updated_at > old.updated_at")',
        'result = plan.when_not_matched_insert_all().execute()',
    ]),
    5: ('medallion.py', '# one question, already answered', [
        'kept = "FROM silver WHERE status <> \'cancelled\' GROUP BY city ORDER BY city"',
        'query = f"SELECT city, count(*) AS orders, sum(amount) AS sales {kept}"',
        'gold = duckdb.sql(query).to_arrow_table()',
    ]),
    6: ('medallion.py', '# every commit is still a readable table', [
        'table = DeltaTable(path, version=version)',
        'old = table.to_pyarrow_table(engine="datafusion")',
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
    parser = argparse.ArgumentParser(description="Lecture 42 part one answers")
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
