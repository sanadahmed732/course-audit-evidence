echo "=== P1 START $(date -u +%H:%M:%S)"
echo "=== LINE 01_01: day-report data/orders.csv"
day-report data/orders.csv
echo "=== EXIT 01_01: $?"
echo "=== LINE 01_03: cat out/report.csv"
cat out/report.csv
echo "=== EXIT 01_03: $?"
echo "=== LINE 01_05: git log --oneline"
git log --oneline
echo "=== EXIT 01_05: $?"
echo "=== LINE 03_01: cd /c/course"
cd /c/course
echo "=== EXIT 03_01: $?"
echo "=== LINE 03_02: mkdir 16"
mkdir 16
echo "=== EXIT 03_02: $?"
echo "=== LINE 03_03: cd 16"
cd 16
echo "=== EXIT 03_03: $?"
echo "=== LINE 03_04: python start_app.py"
python start_app.py
echo "=== EXIT 03_04: $?"
echo "=== LINE 03_05: cd day-report"
cd day-report
echo "=== EXIT 03_05: $?"
echo "=== LINE 03_06: ls parts"
ls parts
echo "=== EXIT 03_06: $?"
echo "=== LINE 04_01: cat data/orders.csv"
cat data/orders.csv
echo "=== EXIT 04_01: $?"
echo "=== LINE 04_03: cat config.toml"
cat config.toml
echo "=== EXIT 04_03: $?"
echo "=== LINE 06_01: mkdir -p src/day_report"
mkdir -p src/day_report
echo "=== EXIT 06_01: $?"
echo "=== LINE 06_02: mv parts/*.py src/day_report/"
mv parts/*.py src/day_report/
echo "=== EXIT 06_02: $?"
echo "=== LINE 06_03: mv parts/pyproject.toml ."
mv parts/pyproject.toml .
echo "=== EXIT 06_03: $?"
echo "=== LINE 06_04: rmdir parts"
rmdir parts
echo "=== EXIT 06_04: $?"
echo "=== LINE 06_05: ls src/day_report"
ls src/day_report
echo "=== EXIT 06_05: $?"
echo "=== LINE 06_07: tail -n 5 pyproject.toml"
tail -n 5 pyproject.toml
echo "=== EXIT 06_07: $?"
echo "=== LINE 07_01: python -m venv .venv"
python -m venv .venv
echo "=== EXIT 07_01: $?"
echo "=== LINE 07_02: source .venv/Scripts/activate"
source .venv/Scripts/activate
echo "=== EXIT 07_02: $?"
echo "=== LINE 07_03: python -m pip install -r needs.txt"
python -m pip install -r needs.txt
echo "=== EXIT 07_03: $?"
echo "=== LINE 07_04: python -m pip freeze > requirements.txt"
python -m pip freeze > requirements.txt
echo "=== EXIT 07_04: $?"
echo "=== LINE 07_06: python -m pip install -e ."
python -m pip install -e .
echo "=== EXIT 07_06: $?"
echo "=== LINE 08_01: day-report data/orders.csv"
day-report data/orders.csv
echo "=== EXIT 08_01: $?"
echo "=== LINE 08_03: git init -b main"
git init -b main
echo "=== EXIT 08_03: $?"
echo "=== LINE 08_03a: git config user.email 'you@example.com'"
git config user.email "you@example.com"
echo "=== EXIT 08_03a: $?"
echo "=== LINE 08_03b: git config user.name 'Your Name'"
git config user.name "Your Name"
echo "=== EXIT 08_03b: $?"
echo "=== LINE 08_04: git add ."
git add .
echo "=== EXIT 08_04: $?"
echo "=== LINE 08_05: git status"
git status
echo "=== EXIT 08_05: $?"
echo "=== LINE 08_07: git commit -m 'Start with an empty tool'"
git commit -m "Start with an empty tool"
echo "=== EXIT 08_07: $?"
echo "=== LINE 10_01: tail -n 24 src/day_report/orders.py"
tail -n 24 src/day_report/orders.py
echo "=== EXIT 10_01: $?"
echo "=== LINE 12_01: code ."
code .
echo "=== EXIT 12_01: $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "12_02" . ; echo "EDITRC 12_02 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "12_03" . ; echo "EDITRC 12_03 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "12_04" . ; echo "EDITRC 12_04 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "12_05" . ; echo "EDITRC 12_05 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "12_06" . ; echo "EDITRC 12_06 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "12_07" . ; echo "EDITRC 12_07 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "12_08" . ; echo "EDITRC 12_08 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "13_01" . ; echo "EDITRC 13_01 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "13_02" . ; echo "EDITRC 13_02 $?"
echo "=== LINE 13_03: cat day.log"
cat day.log
echo "=== EXIT 13_03: $?"
echo "=== LINE 13_05: git add ."
git add .
echo "=== EXIT 13_05: $?"
echo "=== LINE 13_06: git commit -m 'Read and check the orders'"
git commit -m "Read and check the orders"
echo "=== EXIT 13_06: $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "15_01" . ; echo "EDITRC 15_01 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "15_02" . ; echo "EDITRC 15_02 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "15_03" . ; echo "EDITRC 15_03 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "15_04" . ; echo "EDITRC 15_04 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "15_05" . ; echo "EDITRC 15_05 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "15_06" . ; echo "EDITRC 15_06 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "15_07" . ; echo "EDITRC 15_07 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "16_01" . ; echo "EDITRC 16_01 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "16_02" . ; echo "EDITRC 16_02 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "16_03" . ; echo "EDITRC 16_03 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "16_04" . ; echo "EDITRC 16_04 $?"
echo "=== LINE 16_05: day-report data/orders.csv"
day-report data/orders.csv
echo "=== EXIT 16_05: $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "17_01" . ; echo "EDITRC 17_01 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "17_02" . ; echo "EDITRC 17_02 $?"
echo "=== LINE 17_03: cat out/report.csv"
cat out/report.csv
echo "=== EXIT 17_03: $?"
echo "=== LINE 17_05: git add ."
git add .
echo "=== EXIT 17_05: $?"
echo "=== LINE 17_06: git commit -m 'Report by region and save it'"
git commit -m "Report by region and save it"
echo "=== EXIT 17_06: $?"
python ../camera_app.py 1; echo "CAMERA 1 rc=$?"
echo "=== LINE 21_01: python ../check_app.py --part 1"
python ../check_app.py --part 1
echo "=== EXIT 21_01: $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P1.json" "21_03" . ; echo "EDITRC 21_03 $?"
echo "=== LINE 21_04: python ../check_app.py --part 1"
python ../check_app.py --part 1
echo "=== EXIT 21_04: $?"
echo "=== LINE 21_05: git add ."
git add .
echo "=== EXIT 21_05: $?"
echo "=== LINE 21_06: git commit -m 'Finish the command'"
git commit -m "Finish the command"
echo "=== EXIT 21_06: $?"
echo "=== P1 END"