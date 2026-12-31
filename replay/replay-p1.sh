set +e
echo "=== P1 START $(date -u +%H:%M:%S) pwd=$(pwd)"
echo "=== PRESTAGE 0: export PATH='/c/pg18/pgsql/bin:$PATH'"
export PATH="/c/pg18/pgsql/bin:$PATH"
echo "=== PRESTAGE 0 rc=$?"
echo "=== PRESTAGE 1: export PGDATABASE=postgres"
export PGDATABASE=postgres
echo "=== PRESTAGE 1 rc=$?"
echo "=== PRESTAGE 2: mkdir -p /c/vscode/bin && printf '#!/bin/bash\nexec '/c/Users/runnerad"
mkdir -p /c/vscode/bin && printf '#!/bin/bash\nexec "/c/Users/runneradmin/AppData/Local/Programs/Python/Python31411-Capture/python.exe" "$@"\n' > /c/vscode/bin/python && chmod +x /c/vscode/bin/python && /c/vscode/bin/python --version
echo "=== PRESTAGE 2 rc=$?"
echo "=== PRESTAGE 3: mkdir -p /c/course/17/shop-db"
mkdir -p /c/course/17/shop-db
echo "=== PRESTAGE 3 rc=$?"
echo "=== PRESTAGE 4: [ -f /c/course/17/shop-db/pg.env ] || printf 'export PGHOST=localhost\"
[ -f /c/course/17/shop-db/pg.env ] || printf 'export PGHOST=localhost\nexport PGPORT=5432\nexport PGUSER=postgres\nexport PGPASSWORD=%s\nexport PGDATABASE=postgres\n' "${PGPASSWORD:-not-a-real-password}" > /c/course/17/shop-db/pg.env
echo "=== PRESTAGE 4 rc=$?"
echo "=== PRESTAGE 5: mkdir -p /c/course/16/"
mkdir -p /c/course/16/
echo "=== PRESTAGE 5 rc=$?"
echo "=== PRESTAGE 6: cp /d/a/course-audit-evidence/course-audit-evidence/assets/l16/camera_"
cp /d/a/course-audit-evidence/course-audit-evidence/assets/l16/camera_app.py /c/course/16/
echo "=== PRESTAGE 6 rc=$?"
echo "=== PRESTAGE 7: cp /d/a/course-audit-evidence/course-audit-evidence/assets/l16/check_a"
cp /d/a/course-audit-evidence/course-audit-evidence/assets/l16/check_app.py /c/course/16/
echo "=== PRESTAGE 7 rc=$?"
echo "=== PRESTAGE 8: cp /d/a/course-audit-evidence/course-audit-evidence/assets/l16/start_a"
cp /d/a/course-audit-evidence/course-audit-evidence/assets/l16/start_app.py /c/course/16/
echo "=== PRESTAGE 8 rc=$?"
cd /c/course/16 || echo CWD-MISSING
echo "=== LINE 01_01: day-report data/orders.csv [pwd=$(pwd)]"
day-report data/orders.csv
echo "=== EXIT 01_01: $?"
echo "=== LINE 01_03: cat out/report.csv [pwd=$(pwd)]"
cat out/report.csv
echo "=== EXIT 01_03: $?"
echo "=== LINE 01_05: git log --oneline [pwd=$(pwd)]"
git log --oneline
echo "=== EXIT 01_05: $?"
echo "=== LINE 03_01: cd /c/course [pwd=$(pwd)]"
cd /c/course
echo "=== EXIT 03_01: $?"
echo "=== LINE 03_02: mkdir 16 [pwd=$(pwd)]"
mkdir 16
echo "=== EXIT 03_02: $?"
echo "=== LINE 03_03: cd 16 [pwd=$(pwd)]"
cd 16
echo "=== EXIT 03_03: $?"
echo "=== LINE 03_04: python start_app.py [pwd=$(pwd)]"
python start_app.py
echo "=== EXIT 03_04: $?"
echo "=== LINE 03_05: cd day-report [pwd=$(pwd)]"
cd day-report
echo "=== EXIT 03_05: $?"
echo "=== LINE 03_06: ls parts [pwd=$(pwd)]"
ls parts
echo "=== EXIT 03_06: $?"
echo "=== LINE 04_01: cat data/orders.csv [pwd=$(pwd)]"
cat data/orders.csv
echo "=== EXIT 04_01: $?"
echo "=== LINE 04_03: cat config.toml [pwd=$(pwd)]"
cat config.toml
echo "=== EXIT 04_03: $?"
echo "=== LINE 06_01: mkdir -p src/day_report [pwd=$(pwd)]"
mkdir -p src/day_report
echo "=== EXIT 06_01: $?"
echo "=== LINE 06_02: mv parts/*.py src/day_report/ [pwd=$(pwd)]"
mv parts/*.py src/day_report/
echo "=== EXIT 06_02: $?"
echo "=== LINE 06_03: mv parts/pyproject.toml . [pwd=$(pwd)]"
mv parts/pyproject.toml .
echo "=== EXIT 06_03: $?"
echo "=== LINE 06_04: rmdir parts [pwd=$(pwd)]"
rmdir parts
echo "=== EXIT 06_04: $?"
echo "=== LINE 06_05: ls src/day_report [pwd=$(pwd)]"
ls src/day_report
echo "=== EXIT 06_05: $?"
echo "=== LINE 06_07: tail -n 5 pyproject.toml [pwd=$(pwd)]"
tail -n 5 pyproject.toml
echo "=== EXIT 06_07: $?"
echo "=== LINE 07_01: python -m venv .venv [pwd=$(pwd)]"
python -m venv .venv
echo "=== EXIT 07_01: $?"
echo "=== LINE 07_02: source .venv/Scripts/activate [pwd=$(pwd)]"
source .venv/Scripts/activate
echo "=== EXIT 07_02: $?"
echo "=== LINE 07_03: python -m pip install -r needs.txt [pwd=$(pwd)]"
python -m pip install -r needs.txt
echo "=== EXIT 07_03: $?"
echo "=== LINE 07_04: python -m pip freeze > requirements.txt [pwd=$(pwd)]"
python -m pip freeze > requirements.txt
echo "=== EXIT 07_04: $?"
echo "=== LINE 07_06: python -m pip install -e . [pwd=$(pwd)]"
python -m pip install -e .
echo "=== EXIT 07_06: $?"
echo "=== LINE 08_01: day-report data/orders.csv [pwd=$(pwd)]"
day-report data/orders.csv
echo "=== EXIT 08_01: $?"
echo "=== LINE 08_03: git init -b main [pwd=$(pwd)]"
git init -b main
echo "=== EXIT 08_03: $?"
echo "=== LINE 08_03a: git config user.email 'you@example.com' [pwd=$(pwd)]"
git config user.email "you@example.com"
echo "=== EXIT 08_03a: $?"
echo "=== LINE 08_03b: git config user.name 'Your Name' [pwd=$(pwd)]"
git config user.name "Your Name"
echo "=== EXIT 08_03b: $?"
echo "=== LINE 08_04: git add . [pwd=$(pwd)]"
git add .
echo "=== EXIT 08_04: $?"
echo "=== LINE 08_05: git status [pwd=$(pwd)]"
git status
echo "=== EXIT 08_05: $?"
echo "=== LINE 08_07: git commit -m 'Start with an empty tool' [pwd=$(pwd)]"
git commit -m "Start with an empty tool"
echo "=== EXIT 08_07: $?"
echo "=== LINE 10_01: tail -n 24 src/day_report/orders.py [pwd=$(pwd)]"
tail -n 24 src/day_report/orders.py
echo "=== EXIT 10_01: $?"
echo "=== LINE 12_01: code . [pwd=$(pwd)]"
code .
echo "=== EXIT 12_01: $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "12_02" . ; echo "EDITRC 12_02 $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "12_03" . ; echo "EDITRC 12_03 $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "12_04" . ; echo "EDITRC 12_04 $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "12_05" . ; echo "EDITRC 12_05 $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "12_06" . ; echo "EDITRC 12_06 $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "12_07" . ; echo "EDITRC 12_07 $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "12_08" . ; echo "EDITRC 12_08 $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "13_01" . ; echo "EDITRC 13_01 $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "13_02" . ; echo "EDITRC 13_02 $?"
echo "=== LINE 13_03: cat day.log [pwd=$(pwd)]"
cat day.log
echo "=== EXIT 13_03: $?"
echo "=== LINE 13_05: git add . [pwd=$(pwd)]"
git add .
echo "=== EXIT 13_05: $?"
echo "=== LINE 13_06: git commit -m 'Read and check the orders' [pwd=$(pwd)]"
git commit -m "Read and check the orders"
echo "=== EXIT 13_06: $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "15_01" . ; echo "EDITRC 15_01 $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "15_02" . ; echo "EDITRC 15_02 $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "15_03" . ; echo "EDITRC 15_03 $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "15_04" . ; echo "EDITRC 15_04 $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "15_05" . ; echo "EDITRC 15_05 $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "15_06" . ; echo "EDITRC 15_06 $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "15_07" . ; echo "EDITRC 15_07 $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "16_01" . ; echo "EDITRC 16_01 $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "16_02" . ; echo "EDITRC 16_02 $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "16_03" . ; echo "EDITRC 16_03 $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "16_04" . ; echo "EDITRC 16_04 $?"
echo "=== LINE 16_05: day-report data/orders.csv [pwd=$(pwd)]"
day-report data/orders.csv
echo "=== EXIT 16_05: $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "17_01" . ; echo "EDITRC 17_01 $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "17_02" . ; echo "EDITRC 17_02 $?"
echo "=== LINE 17_03: cat out/report.csv [pwd=$(pwd)]"
cat out/report.csv
echo "=== EXIT 17_03: $?"
echo "=== LINE 17_05: git add . [pwd=$(pwd)]"
git add .
echo "=== EXIT 17_05: $?"
echo "=== LINE 17_06: git commit -m 'Report by region and save it' [pwd=$(pwd)]"
git commit -m "Report by region and save it"
echo "=== EXIT 17_06: $?"
python ../camera_app.py 1; echo "CAMERA 1 rc=$?"
echo "=== LINE 21_01: python ../check_app.py --part 1 [pwd=$(pwd)]"
python ../check_app.py --part 1
echo "=== EXIT 21_01: $?"
python "$RP/replay/edit.py" "$RP/out/BEATSET-L16P1.json" "21_03" . ; echo "EDITRC 21_03 $?"
echo "=== LINE 21_04: python ../check_app.py --part 1 [pwd=$(pwd)]"
python ../check_app.py --part 1
echo "=== EXIT 21_04: $?"
echo "=== LINE 21_05: git add . [pwd=$(pwd)]"
git add .
echo "=== EXIT 21_05: $?"
echo "=== LINE 21_06: git commit -m 'Finish the command' [pwd=$(pwd)]"
git commit -m "Finish the command"
echo "=== EXIT 21_06: $?"
echo "=== P1 END pwd=$(pwd)"