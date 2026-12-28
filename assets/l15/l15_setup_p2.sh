#!/usr/bin/env bash
# Off camera, before the exercise page of part two.
set -e
PIN=/c/Users/runneradmin/AppData/Local/Programs/Python/Python31411-Capture/python.exe
cp /c/course/camera_transform.py /c/course/15/camera_transform.py
cd /c/course/15 && "$PIN" camera_transform.py 2
echo SETUP-P2-OK
