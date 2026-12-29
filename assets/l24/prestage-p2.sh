#!/bin/bash
# prestage-p2.sh - the state lecture 24 part two opens on: everything part one left behind.
# The flow is already built and run (warehouse, lake, mart), the bank files are written with the
# JOIN mistake already fixed, the design file carries the right answer, and the project is committed.
set -u
LOG=/d/a/course-audit-evidence/course-audit-evidence/out/prestage-l24p2.log
mkdir -p "$(dirname "$LOG")"
exec > >(tee "$LOG") 2>&1
set -x
REPO='/d/a/course-audit-evidence/course-audit-evidence'
A="$REPO/assets"
echo "PRESTAGE-P2 start"
bash "$A/l21/pg-setup.sh" || exit 1
export PATH="$PATH:/c/Users/runneradmin/pgsql/bin"
command -v psql || { echo "PRESTAGE-P2 NO-PSQL"; exit 1; }
psql -d shop -c "ALTER SCHEMA sales OWNER TO shop" || exit 1
for t in $(psql -d shop -tAc "SELECT tablename FROM pg_tables WHERE schemaname='sales'"); do
  psql -q -d shop -c "ALTER TABLE sales.$t OWNER TO shop" || exit 1
done
mkdir -p /c/course/17/shop-db /c/course/18 /c/course/19 /c/course/20 /c/course/21 || exit 1
cp "$A/l21/pg.env" /c/course/17/shop-db/pg.env || exit 1
cp "$A/l18/start_queries.py" /c/course/18/ || exit 1
cp "$A/l19/start_joins.py" /c/course/19/ || exit 1
cp "$A/l20/start_totals.py" /c/course/20/ || exit 1
cp "$A/l21/start_rows.py" /c/course/21/ || exit 1
for d in 18 19 20 21; do
  cd "/c/course/$d" || exit 1
  s=$(ls start_*.py | head -1)
  python "$s" || exit 1
done
mkdir -p /c/course/23 || exit 1
cp "$A/l23/start_fast.py" "$A/l23/check_fast.py" "$A/l23/camera_fast.py" /c/course/23/ || exit 1
cd /c/course/23 && python start_fast.py || exit 1
cd /c/course/23/shop-fast && source /c/course/17/shop-db/pg.env || exit 1
psql -q -f back.sql || exit 1
# lecture 24 project, built and run as part one left it
mkdir -p /c/course/24 || exit 1
cp "$A/l24/start_flow.py" "$A/l24/check_flow.py" "$A/l24/camera_flow.py" /c/course/24/ || exit 1
cd /c/course/24 && python start_flow.py || exit 1
cd /c/course/24/shop-flow || exit 1
source /c/course/17/shop-db/pg.env || exit 1
psql -c "CREATE DATABASE warehouse" || exit 1
psql -q -d warehouse -f warehouse.sql || exit 1
cp "$A/l24/p2files/extract.sql" "$A/l24/p2files/load.sql" "$A/l24/p2files/transform.sql" "$A/l24/p2files/products.sql" . || exit 1
psql -q -f extract.sql || exit 1
psql -q -d warehouse -f load.sql || exit 1
psql -q -d warehouse -f transform.sql || exit 1
psql -q -d warehouse -f products.sql > /dev/null || exit 1
python ../camera_flow.py 1 || exit 1
# part one ends with the JOIN mistake already fixed: a plain JOIN leaves out the payments that
# never met an order, and mart.money's "unknown" column is exactly those payments
python - <<'PY2'
from pathlib import Path
p = Path("bank/transform.sql")
lines = p.read_text(encoding="utf-8").splitlines(True)
for i, line in enumerate(lines):
    if line.startswith("JOIN raw.orders AS o ON o.order_id = p.order_id"):
        lines[i] = "LEFT " + line
        break
else:
    raise SystemExit("join line not found")
p.write_text("".join(lines), encoding="utf-8", newline="")
print("join fixed")
PY2
grep -n "LEFT JOIN raw.orders" bank/transform.sql || exit 1
psql -q -d warehouse -c "SELECT month, orders, total FROM mart.months ORDER BY month" || exit 1
psql -q -c "SELECT count(*), sum(amount) FROM sales.orders" || exit 1
python ../check_flow.py --part 1 || exit 1
git config --global user.name "Ahmed Sanad" || exit 1
git config --global user.email "sanadahmed732@users.noreply.github.com" || exit 1
git config --global init.defaultBranch main || exit 1
git init -b main || exit 1
git add . || exit 1
git commit -m "Answer part one" || exit 1
# camera_flow 2 writes the design file with the manager's pace wrong, and commits it itself:
# 24-P14 opens on that wrong answer, puts it right and commits the one changed file
python ../camera_flow.py 2 || exit 1
python - <<'PY3'
from pathlib import Path
p = Path("design.csv")
t = p.read_text(encoding="utf-8")
t2 = t.replace("manager,pace,streaming,streaming is faster", "manager,pace,batch,every morning at 8")
if t2 == t:
    raise SystemExit("design line not found")
p.write_text(t2, encoding="utf-8", newline="")
print("design fixed")
PY3
grep -n "^manager" design.csv || exit 1
git add design.csv || exit 1
git commit -m "Let the request decide" || exit 1
git status --short || exit 1
# the till stands at twelve sales before the camera rolls, so 24-P06 opens on 13: the twelve
# are what 24-P02 (six) and 24-P03 (six, filmed in the two-window take) sell in the film
python till.py > /dev/null || exit 1
python till.py > /dev/null || exit 1
python batch.py > /dev/null || exit 1
wc -l < lake/events.jsonl || exit 1
cat out/position.txt || exit 1
[ -d /c/course/24/shop-flow ] || exit 1
echo "PRESTAGE-P2 done"
