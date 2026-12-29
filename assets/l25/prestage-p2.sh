#!/bin/bash
# prestage-p2.sh - what part one leaves behind, rebuilt off camera for part two of lecture 25.
set -u
ASSETS='/d/a/course-audit-evidence/course-audit-evidence/assets/l25'
bash "$ASSETS/pg-setup.sh" || exit 1
mkdir -p /c/course/17/shop-db /c/course/25 || exit 1
cp "$ASSETS/pg.env" /c/course/17/shop-db/pg.env || exit 1
cp "$ASSETS/start_model.py" "$ASSETS/check_model.py" /c/course/25/ || exit 1
# the dry run resolves `python ../check_model.py` against the beatset's cwd (/c/course), so the same
# files also have to sit there or the take is refused before it starts (run 52557728646)
cp "$ASSETS/start_model.py" "$ASSETS/check_model.py" /c/course/ || exit 1
cp "$ASSETS/camera_model.py" /c/course/25/camera_model.py || exit 1
cd /c/course/25 || exit 1
python start_model.py || exit 1
cd shop-model || exit 1
export PGHOST=127.0.0.1 PGPORT=5432 PGUSER=postgres
PSQL='/c/Users/runneradmin/pgsql/bin/psql.exe'
exists=$("$PSQL" -tAc "SELECT 1 FROM pg_database WHERE datname='tanta'" | tr -d '[:space:]')
if [ "$exists" != "1" ]; then "$PSQL" -c 'CREATE DATABASE tanta OWNER shop' >/dev/null || exit 1; fi
# the on-camera commands run as the role in pg.env (shop), so the database and its schemas must be
# owned by that role or sheet.sql stops with "permission denied for database tanta"
"$PSQL" -c 'ALTER DATABASE tanta OWNER TO shop' >/dev/null 2>&1 || true
cp "$ASSETS/tables.sql" . || exit 1
source ../../17/shop-db/pg.env
"$PSQL" -d tanta -f sheet.sql >/dev/null 2>"$PWD/.sheet.err" || { echo "PRESTAGE-P2 sheet.sql failed"; tail -5 "$PWD/.sheet.err"; exit 1; }
"$PSQL" -d tanta -f tables.sql >/dev/null 2>&1 || { echo "PRESTAGE-P2 tables.sql failed"; exit 1; }
"$PSQL" -d tanta -f buying.sql >/dev/null 2>&1 || { echo "PRESTAGE-P2 buying.sql failed"; exit 1; }
python ../camera_model.py 2 || exit 1
git init -q -b main || exit 1
git add . || exit 1
git commit -q -m "Answer part one" || exit 1
echo "PRESTAGE-P2 files=$(ls -1 | wc -l) commit=$(git rev-parse --short HEAD)"
