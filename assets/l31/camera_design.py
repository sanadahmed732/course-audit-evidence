# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts answers in shop-design, with one mistake that is there on purpose, and commits them.
#   python ../camera_design.py 1   for cue 15
#   python ../camera_design.py 2   for cue 31-P15
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-design"

files = {
    "1": {
        "refundsteps.csv": r"""job,step
ask the source which lines are new,extract
copy the new lines as they are,extract
keep only the last line of each refund,transform
take the minus away from an amount,transform
give one name to three spellings of paid,transform
write the rows into report.refunds,load
move the watermark,load
name a refund with no reason No reason,transform
""",
        "refundloads.csv": r"""table,pattern,watermark,why
reasons,full,,4 lines and no date
drivers,incremental,changed_at,it has a date so we take the new ones
stock,full,,everything changes and there is no date
refunds,incremental,written_at,a new line comes each time something happens
visits,incremental,visit_id,200000 lines and an old one never changes
""",
        "refunddesign.md": r"""# Design: the refunds, from the app to the report

- source: shop
- target: report
- runs: every night at 23:30
- in_config: the names of the schemas, the first day, and the days in one step
- not_in_config: the password, which stays in pg.env
""",
    },
    "2": {
        "refundsteps.csv": r"""job,step
ask the source which lines are new,extract
copy the new lines as they are,extract
keep only the last line of each refund,transform
take the minus away from an amount,transform
give one name to three spellings of paid,transform
write the rows into report.refunds,load
move the watermark,load
name a refund with no reason No reason,transform
""",
        "refundloads.csv": r"""table,pattern,watermark,why
reasons,full,,4 lines and no date
drivers,full,,only 60 lines and the app deletes some of them
stock,full,,everything changes and there is no date
refunds,incremental,written_at,a new line comes each time something happens
visits,incremental,visit_id,200000 lines and an old one never changes
""",
        "refunddesign.md": r"""# Design: the refunds, from the app to the report

- source: shop
- target: report
- runs: every night at 23:30
- in_config: the names of the schemas, the first day, and the days in one step
- not_in_config: the password, which stays in pg.env
- watermark: the largest written_at that we loaded
- watermark_moves: after the load, in the same transaction
- quiet_night: it stays where it is
- checkpoint: one after each step, and the first load goes on from the last one
- after_a_failure: nothing of that night, because it is one transaction
- not_seen: a refund that the app deletes
""",
        "refundload.sql": r"""-- One night of the refunds: psql -d design -v ON_ERROR_STOP=1 -f refundload.sql
BEGIN;
CREATE TEMP TABLE new_refunds AS
SELECT * FROM shop.refunds
WHERE written_at > (SELECT watermark FROM control.watermarks WHERE table_name = 'refunds');

INSERT INTO report.refunds
SELECT DISTINCT ON (refund_id) refund_id, status, amount
FROM new_refunds
ORDER BY refund_id, line_id DESC
ON CONFLICT (refund_id) DO UPDATE SET status = EXCLUDED.status, amount = EXCLUDED.amount;

UPDATE control.watermarks
SET watermark = (SELECT max(written_at) FROM new_refunds)
WHERE table_name = 'refunds';
DROP TABLE new_refunds;
COMMIT;
""",
    },
}
messages = {"1": "Sort the jobs, choose the patterns and start the design", "2": "Finish the design and write the load of the refunds"}


def git(*words):
    done = subprocess.run(["git", *words], cwd=PROJECT, capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        print("STOPPED: " + ascii((done.stderr or done.stdout).strip()))
        sys.exit(1)


if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not PROJECT.is_dir():
    print("STOPPED: there is no shop-design here.")
    sys.exit(1)
git("add", ".")
git("commit", "--allow-empty", "-m", "Keep the work of the lecture")
for name, text in files[sys.argv[1]].items():
    (PROJECT / name).write_text(text, encoding="ascii", newline="\n")
git("add", ".")
git("commit", "--allow-empty", "-m", messages[sys.argv[1]])
print("Ready to record")
