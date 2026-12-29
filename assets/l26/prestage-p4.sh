#!/bin/bash
# prestage-p4.sh - the state page 10 of lecture 26 starts from: the shop built, nothing of mart yet.
# Page 10 runs dims.sql itself, so mart is created on camera.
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
: > product.sql || exit 1
: > fact.sql || exit 1
: > short.sql || exit 1
git init -q -b main || exit 1
git add . || exit 1
git commit -q -m "Say what one row is" || exit 1
echo "PRESTAGE-P4 files=$(ls -1 | wc -l) commit=$(git rev-parse --short HEAD)"
