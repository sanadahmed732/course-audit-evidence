#!/bin/bash
# prestage-31.sh - everything the lecture 31 take needs before the camera rolls.
# Nothing here is filmed: the take's cue 2 makes the database and runs tables.sql on camera.
set -u
ASSETS='/d/a/course-audit-evidence/course-audit-evidence/assets/l31'
bash "$ASSETS/pg-setup.sh" || exit 1

mkdir -p /c/course/17/shop-db /c/course/31 || exit 1
cp "$ASSETS/pg.env" /c/course/17/shop-db/pg.env || exit 1
# the learner copies the two scripts into 31/ in cue 2, so they start in C:/course
cp "$ASSETS/start_design.py" "$ASSETS/check_design.py" /c/course/ || exit 1
cp "$ASSETS/camera_design.py" /c/course/31/camera_design.py || exit 1
# input-design stays in assets/: it is the package start_design.py writes, used by the dry run's
# declares list, and it must NOT exist in C:/course/31 before cue 2 makes it on camera.
echo "PRESTAGE31 files=$(ls -1 /c/course/31 | wc -l)"
