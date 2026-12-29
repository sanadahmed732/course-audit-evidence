#!/bin/bash
# prestage-p3.sh - the state the 26-P01 page needs: everything prestage-p2 leaves, plus the stock
# fact built by part two's first page (stock.sql is typed there, so it is not in the tree yet).
set -u
ASSETS='/d/a/course-audit-evidence/course-audit-evidence/assets/l26'
bash "$ASSETS/prestage-p2.sh" || exit 1
export PATH="/c/Users/runneradmin/pgsql/bin:$PATH"
cd /c/course/26/shop-star || exit 1
set -a
. /c/course/17/shop-db/pg.env
set +a
cp "$ASSETS/p1-answers/stock.sql" . || exit 1
psql -d star -f stock.sql || exit 1
git add . || exit 1
git commit -q -m "Build the stock fact" || exit 1
echo "PRESTAGE-P3 files=$(ls -1 | wc -l) commit=$(git rev-parse --short HEAD)"
