"""Lecture 44 part one model answers. HELD BACK FROM LEARNERS.

    python model_answers_lecture_44.py --show
    python model_answers_lecture_44.py --apply --folder lecture-44            (all six steps)
    python model_answers_lecture_44.py --apply --folder lecture-44 --upto 3   (steps 1 to 3)

--apply types each answer under its comment, exactly as on camera.
A step whose first line is already under its comment is left alone.
"""
import argparse
from pathlib import Path

# step: (file, the comment the lines are typed under, the typed lines)
STEPS = {1: ('warehouse.py', '# open the file with duckdb.connect, one connection for the lesson', ['return duckdb.connect(path)']), 2: ('warehouse.py', '# a SQL text that creates raw_sales from the CSV, then run it', ['sql = "CREATE OR REPLACE TABLE raw_sales AS SELECT * FROM read_csv(\'data/sales.csv\', header = true)"', 'con.execute(sql)', 'return con.execute("SELECT COUNT(*) FROM raw_sales").fetchall()[0][0]']), 3: ('warehouse.py', '# a SQL text for the table with a PRIMARY KEY, then load the CSV', ['sql = "CREATE OR REPLACE TABLE dim_customer (customer_id VARCHAR PRIMARY KEY, region VARCHAR, segment VARCHAR)"', 'con.execute(sql)', 'con.execute("INSERT INTO dim_customer SELECT * FROM read_csv(\'data/customers.csv\', header = true)")', 'return con.execute("SELECT COUNT(*) FROM dim_customer").fetchall()[0][0]']), 4: ('warehouse.py', '# a SQL text that joins raw_sales with dim_customer, then run it', ['sql = "CREATE OR REPLACE TABLE fact_sales AS SELECT s.order_line_id, s.order_date, s.customer_id, c.region, s.product, s.qty, s.amount_cents FROM raw_sales s JOIN dim_customer c ON s.customer_id = c.customer_id"', 'con.execute(sql)', 'return con.execute("SELECT COUNT(*) FROM fact_sales").fetchall()[0][0]']), 5: ('warehouse.py', '# read the two SUM values with two queries', ['raw = con.execute("SELECT SUM(amount_cents) FROM raw_sales").fetchall()[0][0]', 'fact = con.execute("SELECT SUM(amount_cents) FROM fact_sales").fetchall()[0][0]', 'return raw == fact']), 6: ('warehouse.py', '# open a transaction, insert one row, roll the change back', ['con.execute("BEGIN TRANSACTION")', 'con.execute("INSERT INTO dim_customer VALUES (\'C999\', \'West\', \'Retail\')")', 'con.execute("ROLLBACK")', 'return con.execute("SELECT COUNT(*) FROM dim_customer").fetchall()[0][0]'])}


def type_answer(folder, step):
    file, after, lines = STEPS[step]
    path = Path(folder) / file
    text = path.read_text(encoding="utf-8").split("\n")
    at = [line.strip() for line in text].index(after)
    indent = text[at][:len(text[at]) - len(text[at].lstrip())]
    if at + 1 < len(text) and text[at + 1].strip() == lines[0]:
        return False
    for offset, line in enumerate(lines):
        text.insert(at + 1 + offset, indent + line)
    path.write_text("\n".join(text), encoding="utf-8", newline="\n")
    return True


def main():
    parser = argparse.ArgumentParser(description="Lecture 44 model answers")
    parser.add_argument("--show", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--folder", default="lecture-44")
    parser.add_argument("--upto", type=int, default=6)
    options = parser.parse_args()
    if options.show:
        for step in sorted(STEPS):
            print(f"step {step}: {STEPS[step][0]}")
            for line in STEPS[step][2]:
                print("    " + line)
        return 0
    if options.apply:
        for step in sorted(STEPS):
            if step <= options.upto:
                done = type_answer(options.folder, step)
                print(f"step {step}: {'typed' if done else 'already there'}")
        return 0
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
