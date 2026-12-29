#!/bin/bash
# prestage-p1.sh - the state the lecture 23 part one shot opens on, built off camera.
# The folders of lectures 17 to 21, the big shop they leave in the database, and the two
# files of lecture 23. There is no folder 23 on purpose: cue 3 films mkdir 23.
set -u
REPO='/d/a/course-audit-evidence/course-audit-evidence'
A="$REPO/assets"
echo "PRESTAGE-P1 start"
bash "$A/l21/pg-setup.sh" || exit 1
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
cp "$A/l23/start_fast.py" "$A/l23/check_fast.py" "$A/l23/camera_fast.py" /c/course/ || exit 1
for f in /c/course/18/shop-queries/fill.sql /c/course/19/shop-joins/payments.sql \
         /c/course/20/shop-totals/lines.sql /c/course/21/shop-rows/feed.sql \
         /c/course/17/shop-db/pg.env /c/course/start_fast.py /c/course/check_fast.py /c/course/camera_fast.py; do
  [ -f "$f" ] || { echo "PRESTAGE-P1 MISSING $f"; exit 1; }
done
[ -d /c/course/23 ] && { echo "PRESTAGE-P1 23-EXISTS"; exit 1; }
git config --global user.name "Ahmed Sanad" || exit 1
git config --global user.email "sanadahmed732@users.noreply.github.com" || exit 1
git config --global init.defaultBranch main || exit 1
echo "PRESTAGE-P1 done folders=$(ls -1 /c/course | tr '\n' ' ')"
