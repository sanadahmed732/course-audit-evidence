#!/bin/bash
# prestage-p2.sh - what part one leaves behind, rebuilt off camera for part two.
set -u
ASSETS='/d/a/course-audit-evidence/course-audit-evidence/assets/l21'
bash "$ASSETS/pg-setup.sh" || exit 1
mkdir -p /c/course/21 /c/course/17/shop-db
cp "$ASSETS/camera_rows.py" /c/course/21/camera_rows.py || exit 1
cp "$ASSETS/start_rows.py" "$ASSETS/check_rows.py" /c/course/21/ || exit 1
cp "$ASSETS/pg.env" /c/course/17/shop-db/pg.env || exit 1
cd /c/course/21 || exit 1
python start_rows.py || exit 1
cd shop-rows || exit 1
cp "$ASSETS/p1-answers/share.sql" "$ASSETS/p1-answers/places.sql" "$ASSETS/p1-answers/above.sql" "$ASSETS/p1-answers/paid.sql" "$ASSETS/p1-answers/top.sql" . || exit 1
cp "$ASSETS/ranks.sql" "$ASSETS/last.sql" "$ASSETS/two.sql" . || exit 1
git init -q -b main || exit 1
git add . || exit 1
git commit -q -m "Answer part one" || exit 1
echo "PRESTAGE-P2 files=$(ls -1 | wc -l) commit=$(git rev-parse --short HEAD)"
git log --oneline -1
