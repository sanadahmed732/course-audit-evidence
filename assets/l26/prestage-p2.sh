#!/bin/bash
# prestage-p2.sh - what part one leaves behind, rebuilt off camera for part two.
# The star database is built the way part one built it: source.sql, dims.sql, then the four
# files part one typed on camera, copied in from p1-answers (product, fact with the coalesce
# fix, short, grain.csv with its three lines). returns.sql is left out on purpose: part two's
# matrix page then shows the four facts of the kit's own run-log.
set -u
ASSETS='/d/a/course-audit-evidence/course-audit-evidence/assets/l26'
bash "$ASSETS/pg-setup.sh" || exit 1
export PATH="/c/Users/runneradmin/pgsql/bin:$PATH"
mkdir -p /c/course/26 /c/course/17/shop-db
cp "$ASSETS/pg.env" /c/course/17/shop-db/pg.env || exit 1
cp "$ASSETS/start_star.py" "$ASSETS/check_star.py" "$ASSETS/camera_star.py" /c/course/26/ || exit 1
cd /c/course/26 || exit 1
python start_star.py || exit 1
cd shop-star || exit 1
set -a
. /c/course/17/shop-db/pg.env
set +a
psql -d postgres -c "CREATE DATABASE star" || exit 1
psql -d star -f source.sql || exit 1
psql -d star -f dims.sql || exit 1
cp "$ASSETS/p1-answers/product.sql" "$ASSETS/p1-answers/fact.sql" "$ASSETS/p1-answers/short.sql" "$ASSETS/p1-answers/grain.csv" . || exit 1
# the two files part two types on camera are made empty here, so the page opens a named file
# and Ctrl+S saves it in place: the Save As dialog is what failed run 52510008377
: > stock.sql || exit 1
: > orders.sql || exit 1
psql -d star -f product.sql || exit 1
psql -d star -f fact.sql || exit 1
psql -d star -f short.sql || exit 1
psql -d star -f week.sql || exit 1
git init -q -b main || exit 1
git add . || exit 1
git commit -q -m "Say what one row is" || exit 1
echo "PRESTAGE-P2 files=$(ls -1 | wc -l) commit=$(git rev-parse --short HEAD)"
