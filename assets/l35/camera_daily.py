# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts answers in shop-daily, with one mistake that is there on purpose, and commits them.
#   python ../camera_daily.py 1   for cue 15
#   python ../camera_daily.py 2   for cue 35-P17
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-daily"

files = {
    "1": {
        "refunds.py": r'''# Loads the refunds that arrived on one day: python refunds.py 2026-12-14
import sys
from datetime import date

from sqlalchemy import text

READ = text("""
SELECT DISTINCT ON (refund_id) number, refund_id, refunded_at, amount, reason
FROM app.refund_messages
WHERE sent_at::date = :day
ORDER BY refund_id, number
""")
WRITE = text("""
INSERT INTO house.refunds VALUES (:refund_id, :number, :refunded_at, :amount, :reason)
ON CONFLICT (refund_id) DO UPDATE
SET number = EXCLUDED.number, amount = EXCLUDED.amount, reason = EXCLUDED.reason
""")


def one_day(day, source, target):
    """Load the refund messages that arrived on this day. It gives back how many refunds."""
    with source.connect() as reading:
        rows = [dict(row) for row in reading.execute(READ, {"day": day}).mappings()]
    if rows:
        with target.begin() as writing:
            writing.execute(WRITE, rows)
    return len(rows)


if __name__ == "__main__":
    from engines import source, target
    print("refunds", one_day(date.fromisoformat(sys.argv[1]), source, target))
''',
    },
    "2": {
        "refunds.py": r'''# Loads the refunds that arrived on one day: python refunds.py 2026-12-14
import sys
import time
from datetime import date, timedelta

from sqlalchemy import text
from sqlalchemy.exc import DBAPIError, OperationalError

READ = text("""
SELECT DISTINCT ON (refund_id) number, refund_id, refunded_at, amount, reason
FROM app.refund_messages
WHERE sent_at::date = :day
ORDER BY refund_id, number DESC
""")
WRITE = text("""
INSERT INTO house.refunds VALUES (:refund_id, :number, :refunded_at, :amount, :reason)
ON CONFLICT (refund_id) DO UPDATE
SET number = EXCLUDED.number, amount = EXCLUDED.amount, reason = EXCLUDED.reason
WHERE house.refunds.number < EXCLUDED.number
""")
TOTAL = text("""
INSERT INTO house.refund_days
SELECT refunded_at::date, count(*), sum(amount)
FROM house.refunds
WHERE refunded_at::date = :day
GROUP BY refunded_at::date
ON CONFLICT (day) DO UPDATE
SET refunds = EXCLUDED.refunds, money = EXCLUDED.money
""")


def once(day, source, target):
    """The refunds of one day and the totals that they touch, in one transaction."""
    with source.connect() as reading:
        rows = [dict(row) for row in reading.execute(READ, {"day": day}).mappings()]
    if rows:
        with target.begin() as writing:
            writing.execute(WRITE, rows)
            for touched in sorted({row["refunded_at"].date() for row in rows}):
                writing.execute(TOTAL, {"day": touched})
    return len(rows)


def one_day(day, source, target):
    """Load the refund messages that arrived on this day. It gives back how many refunds."""
    for turn in range(5):
        try:
            return once(day, source, target)
        except DBAPIError:
            if turn == 4:
                raise
            time.sleep(2 ** turn)


def backfill(first, last, source, target):
    """Run each day from first to last. It gives back the days that failed."""
    failed = []
    day = first
    while day <= last:
        try:
            one_day(day, source, target)
        except DBAPIError:
            failed.append(day)
        day += timedelta(days=1)
    return failed


if __name__ == "__main__":
    from engines import source, target
    print("refunds", one_day(date.fromisoformat(sys.argv[1]), source, target))
''',
    },
}
messages = {"1": "Load the refunds of one day", "2": "Load any day again, and many days"}


def git(*words):
    done = subprocess.run(["git", *words], cwd=PROJECT, capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        print("STOPPED: " + ascii((done.stderr or done.stdout).strip()))
        sys.exit(1)


if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not PROJECT.is_dir():
    print("STOPPED: there is no shop-daily here.")
    sys.exit(1)
git("add", ".")
git("commit", "--allow-empty", "-m", "Keep the work of the lecture")
for name, text in files[sys.argv[1]].items():
    (PROJECT / name).write_text(text, encoding="ascii", newline="\n")
git("add", ".")
git("commit", "--allow-empty", "-m", messages[sys.argv[1]])
print("Ready to record")
