#!/bin/bash
# prestage-p2.sh - what part one of lecture 29 leaves behind, rebuilt off camera for part two.
# The machine is clean on every run, so part two cannot inherit part one: this replays part one's
# psql files, the two files the pages wrote, and the two commits, in the order of the kit run-log.
set -u
R='/d/a/course-audit-evidence/course-audit-evidence'
echo "PRESTAGE-L29P2 start"
bash "$R/assets/l29/prestage-pg.sh" || exit 1
# prestage-pg.sh exports PATH inside its own shell, so the binaries are not on PATH here:
# the first run of this script died on `psql: command not found` at the first CREATE DATABASE.
PGBIN=''
for d in /c/Users/runneradmin/pgsql/bin /c/pg18/pgsql/bin '/c/Program Files/PostgreSQL/18/bin'; do
  [ -x "$d/psql.exe" ] && { PGBIN="$d"; break; }
done
[ -n "$PGBIN" ] || { echo "PRESTAGE-L29 NO-PSQL-BIN"; exit 1; }
export PATH="/c/vscode/bin:$PGBIN:$PATH"
psql --version || exit 1
# the shim /c/vscode/bin/python is the interpreter pip installed into; the runner's own
# python is a different one and has no sqlalchemy (run 52585264174 died there).
python -c "import sqlalchemy, psycopg" || { echo "PRESTAGE-L29 WRONG-PYTHON $(command -v python)"; exit 1; }
mkdir -p /c/course/29 || exit 1
cp "$R/assets/l29/camera_spec.py" "$R/assets/l29/check_spec.py" "$R/assets/l29/start_spec.py" /c/course/29/ || exit 1
cd /c/course/29 && python start_spec.py || exit 1
cd /c/course/29/shop-spec || exit 1
git init -q -b main || exit 1
. /c/course/17/shop-db/pg.env || exit 1
psql -c "CREATE DATABASE delivery" || exit 1
psql -d delivery -q -f tables.sql || exit 1
psql -d delivery -q -f sales.sql || exit 1
psql -d delivery -q -f week.sql || exit 1
psql -d delivery -q -v now='2026-12-19 09:00' -f fresh.sql || exit 1
psql -d delivery -q -f sales.sql || exit 1
cat > spec.md <<'MD'
# Weekly sales by branch

- question: How much did each branch sell each week?
- decision: Every Saturday the owner sends more stock to the branch that sold the most.
- reader: the owner
- metric: sales, the amount of the orders that are not cancelled
- excludes: cancelled orders, refunds and delivery fees
- unit: EGP
- grain: one branch in one week
- key: week_start branch
- week: starts on Saturday
- ready_by: Saturday 09:00
- max_age_hours: 9
MD
cat > refunds.md <<'MD'
# Monthly refunds by branch and reason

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
MD
git add . >/dev/null || exit 1
git commit -q --allow-empty -m "Write the page of the weekly sales" || exit 1
git add . >/dev/null || exit 1
git commit -q --allow-empty -m "Say the day and the hour" || exit 1
# no check here: the prestage builds part one's end state (1000 rows), and the check that
# expects the part-two numbers runs inside a part-two page, not here (Main, 20:38).
{
  echo "db=$(psql -d delivery -tAc 'SELECT current_database()')"
  echo "orders=$(psql -d delivery -tAc 'SELECT count(*) FROM shop.orders')"
  echo "weeks=$(psql -d delivery -tAc 'SELECT count(*) FROM finance.closed_weeks')"
  echo "loads=$(psql -d delivery -tAc 'SELECT count(*) FROM shop.loads')"
  echo "git=$(git log --oneline | wc -l) files=$(ls -1 | wc -l)"
} | tee "$R/out/prestage-l29p2-proof.txt"
echo "PRESTAGE-L29P2 done"
