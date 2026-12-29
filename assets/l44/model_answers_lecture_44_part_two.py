"""Lecture 44 part two model answers. HELD BACK FROM LEARNERS.

    python model_answers_lecture_44_part_two.py --show
    python model_answers_lecture_44_part_two.py --apply --folder lecture-44            (all six steps)
    python model_answers_lecture_44_part_two.py --apply --folder lecture-44 --upto 3   (steps 1 to 3)

--apply types each answer under its comment, exactly as on camera.
A step whose first line is already under its comment is left alone.
"""
import argparse
from pathlib import Path

# step: (file, the comment the lines are typed under, the typed lines)
STEPS = {1: ('serving.py', '# a SQL text that reads the batch file, then run it', ['sql = f"CREATE OR REPLACE TABLE stg_sales AS SELECT * FROM read_csv(\'{path}\', header = true)"', 'con.execute(sql)', 'return con.execute("SELECT COUNT(*) FROM stg_sales").fetchall()[0][0]']), 2: ('serving.py', '# a SQL text with QUALIFY that keeps the first row of each key', ['sql = "CREATE OR REPLACE TABLE stg_clean AS SELECT * FROM stg_sales QUALIFY row_number() OVER (PARTITION BY order_line_id ORDER BY order_date) = 1"', 'con.execute(sql)', 'return con.execute("SELECT COUNT(*) FROM stg_clean").fetchall()[0][0]']), 3: ('serving.py', '# open a transaction, delete the old lines, insert the new ones', ['con.execute("BEGIN TRANSACTION")', 'con.execute("DELETE FROM fact_sales WHERE order_line_id IN (SELECT order_line_id FROM stg_clean)")', 'con.execute("INSERT INTO fact_sales SELECT s.order_line_id, s.order_date, s.customer_id, c.region, s.product, s.qty, s.amount_cents FROM stg_clean s JOIN dim_customer c ON s.customer_id = c.customer_id")', 'con.execute("COMMIT")', 'return con.execute("SELECT COUNT(*) FROM fact_sales").fetchall()[0][0]']), 4: ('serving.py', '# count the rows, then count the keys that appear more than once', ['rows = con.execute("SELECT COUNT(*) FROM fact_sales").fetchall()[0][0]', 'dups = con.execute("SELECT COUNT(*) FROM (SELECT order_line_id FROM fact_sales GROUP BY order_line_id HAVING COUNT(*) > 1)").fetchall()[0][0]', 'return {"rows": rows, "duplicate_keys": dups}']), 5: ('serving.py', '# a SQL text that aggregates fact_sales by region and month', ['sql = "CREATE OR REPLACE TABLE mart_region_month AS SELECT region, strftime(order_date, \'%Y-%m\') AS month, SUM(amount_cents) AS revenue_cents, COUNT(*) AS lines FROM fact_sales GROUP BY 1, 2"', 'con.execute(sql)', 'con.execute("CREATE OR REPLACE VIEW serving_region_month AS SELECT * FROM mart_region_month")', 'return con.execute("SELECT COUNT(*) FROM serving_region_month").fetchall()[0][0]']), 6: ('serving.py', '# run upsert_fact twice and compare the two answers', ['first = upsert_fact(con)', 'second = upsert_fact(con)', 'return first == second'])}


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
