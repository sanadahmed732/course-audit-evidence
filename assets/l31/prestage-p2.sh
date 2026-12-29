#!/bin/bash
# prestage-p2.sh - rebuild part one's end state off camera, so part two starts where part one stopped.
# Nothing here is filmed: every line below is what part one put on disk at cues 3 to 15.
set -u
ASSETS='/d/a/course-audit-evidence/course-audit-evidence/assets/l31'
bash "$ASSETS/pg-setup.sh" || exit 1
mkdir -p /c/course/17/shop-db /c/course/30/shop-profile /c/course/31/shop-design || exit 1
cp "$ASSETS/pg.env" /c/course/17/shop-db/pg.env || exit 1
cp "$ASSETS/start_design.py" "$ASSETS/check_design.py" "$ASSETS/camera_design.py" /c/course/ || exit 1
cp "$ASSETS/start_design.py" "$ASSETS/check_design.py" "$ASSETS/camera_design.py" /c/course/31/ || exit 1
cp "$ASSETS/map.csv" /c/course/30/shop-profile/map.csv || exit 1
# the package start_design.py writes, plus the three files part one wrote on camera
cp "$ASSETS"/input-design/* /c/course/31/shop-design/ || exit 1
cp "$ASSETS/endstate-p2/config.json" "$ASSETS/endstate-p2/loads.csv" "$ASSETS/endstate-p2/design.md" /c/course/31/shop-design/ || exit 1
PSQL=$(command -v psql || true)
[ -n "$PSQL" ] || PSQL=/c/pg18/pgsql/bin/psql.exe
[ -x "$PSQL" ] || PSQL=/c/Users/runneradmin/pgsql/bin/psql.exe
"$PSQL" --version || exit 1
cd /c/course/31/shop-design || exit 1
source /c/course/17/shop-db/pg.env
"$PSQL" -c "CREATE DATABASE design" || exit 1
"$PSQL" -d design -f tables.sql >/dev/null || { echo "PRESTAGE-P2 tables.sql failed"; exit 1; }
"$PSQL" -d design -f oneshot.sql >/dev/null || { echo "PRESTAGE-P2 oneshot.sql failed"; exit 1; }
"$PSQL" -d design -f steps.sql >/dev/null || { echo "PRESTAGE-P2 steps.sql failed"; exit 1; }
"$PSQL" -d design -f facts.sql >/dev/null || { echo "PRESTAGE-P2 facts.sql failed"; exit 1; }
# part one's last page keeps refundloads.csv and removes the other two, off camera
( cd /c/course/31 && python camera_design.py 1 >/dev/null 2>&1 ) || true
rm -f /c/course/31/shop-design/refundsteps.csv /c/course/31/shop-design/refunddesign.md
git init -q -b main || exit 1
git config user.email capture@local; git config user.name capture
git add -A || exit 1
git commit -q -m "Write the first half of the design" || exit 1
git commit -q --allow-empty -m "Load all the drivers every night" || exit 1
echo "PRESTAGE-P2 files=$(ls -1 | wc -l) dir=$PWD"
