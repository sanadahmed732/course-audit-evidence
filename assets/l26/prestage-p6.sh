#!/bin/bash
# prestage-p6.sh - the state page 13 of lecture 26 starts from: the star database built to the point
# where mart.fact_sales is full, so the page only draws the picture.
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
psql -d star -f product.sql || exit 1
psql -d star -f fact.sql || exit 1
psql -d star -f short.sql || exit 1
psql -d star -f week.sql || exit 1
git init -q -b main || exit 1
git add . || exit 1
git commit -q -m "Say what one row is" || exit 1
EDGE='/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
CHROME='/c/Program Files/Google/Chrome/Application/chrome.exe'
if [ -x "$EDGE" ]; then echo "BROWSER=msedge"; elif [ -x "$CHROME" ]; then echo "BROWSER=chrome"; else echo "BROWSER=MISSING"; exit 1; fi
echo "PRESTAGE-P6 files=$(ls -1 | wc -l) commit=$(git rev-parse --short HEAD) fact=$(psql -d star -At -c 'SELECT count(*) FROM mart.fact_sales')"
