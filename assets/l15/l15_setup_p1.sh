#!/usr/bin/env bash
# Off camera, before the exercise page of part one: the learner's own setup, then the
# unfinished answers camera_transform.py leaves in branch-report.
set -e
PIN=/c/Users/runneradmin/AppData/Local/Programs/Python/Python31411-Capture/python.exe
cd /c/course/15/branch-report
"$PIN" -m venv .venv
.venv/Scripts/python.exe -m pip install --quiet -r needs.txt
.venv/Scripts/python.exe -m pip freeze > requirements.txt
cp /c/course/camera_transform.py /c/course/15/camera_transform.py
cd /c/course/15 && "$PIN" camera_transform.py 1
echo SETUP-P1-OK
