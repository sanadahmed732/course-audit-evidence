#!/bin/sh
# Off-camera: build the state lecture four has reached after cue 21, for the
# second take (cues 25 to 40). Every command here was filmed in the first take.
set -e
git config --global user.name "Course Student"
git config --global user.email "course-student@users.noreply.github.com"
cd /c/course/04
python start_project.py
cd orders-report
printf '.env\nlogs/\n' > .gitignore
git init -q -b main
git add .
git commit -q -m "Add daily orders report"
sed -i 's/ONLY_PAID = False/ONLY_PAID = True/' scripts/report.py
git add scripts/report.py
git commit -q -m "Count paid orders only"
git switch -q -c count-units
sed -i 's/SHOW_UNITS = False/SHOW_UNITS = True/' scripts/report.py
git add scripts/report.py
git commit -q -m "Show total units"
git switch -q main
git merge -q --ff-only count-units
git switch -q -c show-biggest
sed -i 's/SHOW_BIGGEST = False/SHOW_BIGGEST = True/' scripts/report.py
git add scripts/report.py
git commit -q -m "Show the biggest order"
git switch -q main
echo "PREP-STATE:"
git log --oneline main
git branch
git status --porcelain | wc -l
