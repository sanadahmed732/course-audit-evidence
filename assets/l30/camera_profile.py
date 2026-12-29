# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts answers in shop-profile, with one mistake that is there on purpose, and commits them.
#   python ../camera_profile.py 1   for cue 16
#   python ../camera_profile.py 2   for cue 30-P15
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-profile"

files = {
    "1": {
        "refundsize.sql": r"""-- How much is there, and how old is it? psql -d profile -v now='2026-12-01 10:00' -f refundsize.sql
WITH latest AS (
    SELECT max(arrived_at) AS data_until
    FROM shop.arrivals
    WHERE feed = 'refunds' AND arrived_at <= timestamp :'now'
)
SELECT count(*) AS lines, count(DISTINCT refund_id) AS refunds, data_until,
    round(extract(epoch FROM timestamp :'now' - data_until) / 3600, 1) AS age_hours
FROM shop.refunds, latest
GROUP BY data_until;
""",
        "refundprofile.md": r"""# Source profile: the refunds of the app

- one_line: one refund, and some refunds are sent twice
- lines: 111
- refunds: 102
- arrives: every night at 23:00
- missing_nights: 3
- asked_age_hours: 10
- age_hours: 11
- fresh_enough: no
""",
    },
    "2": {
        "refundsize.sql": r"""-- How much is there, and how old is it? psql -d profile -v now='2026-12-01 10:00' -f refundsize.sql
WITH latest AS (
    SELECT max(data_until) AS data_until
    FROM shop.arrivals
    WHERE feed = 'refunds' AND arrived_at <= timestamp :'now'
)
SELECT count(*) AS lines, count(DISTINCT refund_id) AS refunds, data_until,
    round(extract(epoch FROM timestamp :'now' - data_until) / 3600, 1) AS age_hours
FROM shop.refunds, latest
GROUP BY data_until;
""",
        "refundprofile.md": r"""# Source profile: the refunds of the app

- one_line: one refund, and some refunds are sent twice
- lines: 111
- refunds: 102
- arrives: every night at 23:00
- missing_nights: 3
- asked_age_hours: 10
- age_hours: 13
- fresh_enough: no
- no_reason: 12
- repeated_refunds: 9
- below_zero: 13
- no_paid_day: 17
- to_ask: Can the app send the last day of the month after midnight?
""",
        "refundvalues.sql": r"""-- What is wrong with the values, and how often? psql -d profile -f refundvalues.sql
SELECT 'no reason' AS problem, count(*) AS lines
FROM shop.refunds AS r
LEFT JOIN shop.reasons AS s ON s.reason_id = r.reason_id
WHERE s.reason_id IS NULL
UNION ALL
SELECT 'repeated refunds', count(*) - count(DISTINCT refund_id) FROM shop.refunds
UNION ALL
SELECT 'below zero', count(*) FROM shop.refunds WHERE amount < 0
UNION ALL
SELECT 'no paid day', count(*) FROM shop.refunds WHERE paid_at IS NULL;
""",
        "refundmap.csv": r"""target,source,rule,known,seen
month,shop.refunds.paid_at,the month in which the money went back,yes,17 lines have no paid day and all are rejected
branch,shop.branches.name,the branch of the order,yes,0 lines have an order with no branch
reason,shop.reasons.reason,left join on reason_id and the rest is No reason,yes,12 lines have no reason
refunds,shop.refunds.amount,add up each paid refund once and without its minus,yes,9 repeated lines and 13 below zero
status,shop.refunds.status,as it is,yes,94 paid and 17 rejected
whose_fault,,Who decides whose fault each reason is?,ask
""",
    },
}
messages = {"1": "Profile the size and the age of the refunds", "2": "Finish the profile of the refunds and correct the map"}


def git(*words):
    done = subprocess.run(["git", *words], cwd=PROJECT, capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        print("STOPPED: " + ascii((done.stderr or done.stdout).strip()))
        sys.exit(1)


if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not PROJECT.is_dir():
    print("STOPPED: there is no shop-profile here.")
    sys.exit(1)
git("add", ".")
git("commit", "--allow-empty", "-m", "Keep the work of the lecture")
for name, text in files[sys.argv[1]].items():
    (PROJECT / name).write_text(text, encoding="ascii", newline="\n")
git("add", ".")
git("commit", "--allow-empty", "-m", messages[sys.argv[1]])
print("Ready to record")
