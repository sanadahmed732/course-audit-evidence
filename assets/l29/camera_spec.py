# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts answers in shop-spec, with one mistake that is there on purpose, and commits them.
#   python ../camera_spec.py 1   for cue 14
#   python ../camera_spec.py 2   for cue 29-P14
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-spec"

files = {
    "1": {
        "refunds.md": r"""# Monthly refunds by branch and reason

- question: How much money went back to customers each month, by branch and by reason?
- decision: On the first day of the month the owner calls the branch with the most refunds and asks about its biggest reason.
- reader: the owner
- metric: refunds, the amount of the refunds that were paid
- excludes: rejected refunds and delivery fees
- unit: EGP
- grain: one reason in one branch in one month
- key: month branch reason
- month_of: refund
- ready_by: real time
- max_age_hours: 0
""",
    },
    "2": {
        "refunds.md": r"""# Monthly refunds by branch and reason

- question: How much money went back to customers each month, by branch and by reason?
- decision: On the first day of the month the owner calls the branch with the most refunds and asks about its biggest reason.
- reader: the owner
- metric: refunds, the amount of the refunds that were paid
- excludes: rejected refunds and delivery fees
- unit: EGP
- grain: one reason in one branch in one month
- key: month branch reason
- month_of: refund
- ready_by: day 1 10:00
- max_age_hours: 10
- allowed_error_percent: 0.5
- against: finance.closed_months
- missing_rows: 0
- repeated_keys: 0
- out_of_scope: whose fault each reason is
- signed_by: the owner on 2026-12-20
""",
        "refundmap.csv": r"""target,source,rule,known
month,shop.refunds.refunded_at,the month in which the money went back,yes
branch,shop.branches.name,the branch of the order,yes
reason,shop.reasons.reason,join on reason_id,yes
refunds,shop.refunds.amount,add up the refunds that were paid,yes
whose_fault,,Who decides whose fault each reason is?,ask
""",
        "refundtest.sql": r"""-- The tests of refunds.md: psql -d delivery -v now='2026-12-01 10:00' -f refundtest.sql
WITH tests (test, allowed, found) AS (
    SELECT 'repeated keys', 0, count(*) - count(DISTINCT (month, branch, reason))
    FROM report.monthly_refunds
    UNION ALL
    SELECT 'missing rows', 0, count(*)
    FROM finance.closed_months AS c
    LEFT JOIN report.monthly_refunds AS r USING (month, branch, reason)
    WHERE r.refunds IS NULL
    UNION ALL
    SELECT 'difference in percent', 0.5, abs(sum(r.refunds) - sum(c.refunds)) * 100 / sum(c.refunds)
    FROM finance.closed_months AS c
    JOIN report.monthly_refunds AS r USING (month, branch, reason)
    UNION ALL
    SELECT 'age in hours', 10, extract(epoch FROM timestamp :'now' - loaded_until) / 3600
    FROM shop.loads
    WHERE report = 'monthly_refunds'
)
SELECT test, allowed, round(found, 2) AS found, CASE WHEN found <= allowed THEN 'PASS' ELSE 'FAIL' END AS result
FROM tests;
""",
    },
}
messages = {"1": "Write the first half of the refunds page", "2": "Finish the refunds page, the map and the tests"}


def git(*words):
    done = subprocess.run(["git", *words], cwd=PROJECT, capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        print("STOPPED: " + ascii((done.stderr or done.stdout).strip()))
        sys.exit(1)


if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not PROJECT.is_dir():
    print("STOPPED: there is no shop-spec here.")
    sys.exit(1)
git("add", ".")
git("commit", "--allow-empty", "-m", "Keep the work of the lecture")
for name, text in files[sys.argv[1]].items():
    (PROJECT / name).write_text(text, encoding="ascii", newline="\n")
git("add", ".")
git("commit", "--allow-empty", "-m", messages[sys.argv[1]])
print("Ready to record")
