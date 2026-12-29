#!/bin/bash
# prestage-p1.sh - the state the lecture 24 part one shot opens on, built off camera.
# Lecture 17 to 21 folders and their shop, the lecture 23 project (so that 23/shop-fast/back.sql
# and big.sql exist), and the two files of lecture 24. There is no folder 24 and no database
# named warehouse on purpose: cue 3 films mkdir 24, cue 8 films CREATE DATABASE warehouse.
set -u
LOG=/d/a/course-audit-evidence/course-audit-evidence/out/prestage-l24.log
mkdir -p "$(dirname "$LOG")"
exec > >(tee "$LOG") 2>&1
set -x
REPO='/d/a/course-audit-evidence/course-audit-evidence'
A="$REPO/assets"
echo "PRESTAGE-P1 start"
bash "$A/l21/pg-setup.sh" || exit 1
# pg-setup.sh exports PATH only inside its own shell; the calls below need psql here
export PATH="$PATH:/c/Users/runneradmin/pgsql/bin"
command -v psql || { echo "PRESTAGE-P1 NO-PSQL"; exit 1; }
# the filmed terminal connects as the role shop, and the lecture 23 files truncate and index the
# sales tables: give that role the tables themselves, not only the row privileges pg-setup grants
psql -d shop -c "ALTER SCHEMA sales OWNER TO shop" || exit 1
for t in $(psql -d shop -tAc "SELECT tablename FROM pg_tables WHERE schemaname='sales'"); do
  psql -q -d shop -c "ALTER TABLE sales.$t OWNER TO shop" || exit 1
done
psql -q -d shop -c "GRANT ALL ON ALL TABLES IN SCHEMA sales TO shop" || exit 1
psql -q -d shop -c "GRANT TRUNCATE, REFERENCES, TRIGGER ON ALL TABLES IN SCHEMA sales TO shop" || exit 1
psql -q -d shop -c "ALTER DEFAULT PRIVILEGES IN SCHEMA sales GRANT ALL ON TABLES TO shop" || exit 1
echo "PRESTAGE-P1 grants done"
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
# lecture 23: the project folder the flow reads from
mkdir -p /c/course/23 || exit 1
cp "$A/l23/start_fast.py" "$A/l23/check_fast.py" "$A/l23/camera_fast.py" /c/course/23/ || exit 1
cd /c/course/23 || exit 1
python start_fast.py || exit 1
cd /c/course/23/shop-fast || exit 1
source /c/course/17/shop-db/pg.env || exit 1
psql -q -f back.sql || exit 1
# lecture 24 files, and the folder must NOT exist yet
cp "$A/l24/start_flow.py" "$A/l24/check_flow.py" "$A/l24/camera_flow.py" /c/course/ || exit 1
for f in /c/course/17/shop-db/pg.env /c/course/23/shop-fast/back.sql /c/course/23/shop-fast/big.sql \
         /c/course/start_flow.py /c/course/check_flow.py /c/course/camera_flow.py; do
  [ -f "$f" ] || { echo "PRESTAGE-P1 MISSING $f"; exit 1; }
done
[ -d /c/course/24 ] && { echo "PRESTAGE-P1 24-EXISTS"; exit 1; }
psql -tAc "SELECT datname FROM pg_database WHERE datname='warehouse'" | grep -q warehouse && { echo "PRESTAGE-P1 WAREHOUSE-EXISTS"; exit 1; }
psql -tAc "SELECT count(*), sum(amount) FROM sales.orders WHERE ordered_on >= '2026-12-01'" || exit 1
psql -tAc "SELECT to_char(ordered_on,'YYYY-MM') m, count(*), sum(amount) FROM sales.orders GROUP BY 1 ORDER BY 1" || exit 1
git config --global user.name "Ahmed Sanad" || exit 1
git config --global user.email "sanadahmed732@users.noreply.github.com" || exit 1
git config --global init.defaultBranch main || exit 1
echo "PRESTAGE-P1 done folders=$(ls -1 /c/course | tr '\n' ' ')"
