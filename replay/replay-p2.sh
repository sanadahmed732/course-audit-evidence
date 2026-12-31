echo "=== P2 START $(date -u +%H:%M:%S)"
echo "=== LINE 16-P01_01: day-report data/orders.csv"
day-report data/orders.csv
echo "=== EXIT 16-P01_01: $?"
echo "=== LINE 16-P01_03: python -m pytest -q"
python -m pytest -q
echo "=== EXIT 16-P01_03: $?"
echo "=== LINE 16-P02_01: mkdir tests"
mkdir tests
echo "=== EXIT 16-P02_01: $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P02_02" . ; echo "EDITRC 16-P02_02 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P02_03" . ; echo "EDITRC 16-P02_03 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P02_04" . ; echo "EDITRC 16-P02_04 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P02_05" . ; echo "EDITRC 16-P02_05 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P02_06" . ; echo "EDITRC 16-P02_06 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P02_07" . ; echo "EDITRC 16-P02_07 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P02_08" . ; echo "EDITRC 16-P02_08 $?"
echo "=== LINE 16-P02_09: python -m pytest -q"
python -m pytest -q
echo "=== EXIT 16-P02_09: $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P03_01" . ; echo "EDITRC 16-P03_01 $?"
echo "=== LINE 16-P03_02: git restore src/day_report/orders.py"
git restore src/day_report/orders.py
echo "=== EXIT 16-P03_02: $?"
echo "=== LINE 16-P03_03: python -m pytest -q"
python -m pytest -q
echo "=== EXIT 16-P03_03: $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P04_01" . ; echo "EDITRC 16-P04_01 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P04_02" . ; echo "EDITRC 16-P04_02 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P04_03" . ; echo "EDITRC 16-P04_03 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P04_04" . ; echo "EDITRC 16-P04_04 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P04_05" . ; echo "EDITRC 16-P04_05 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P04_06" . ; echo "EDITRC 16-P04_06 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P04_07" . ; echo "EDITRC 16-P04_07 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P04_08" . ; echo "EDITRC 16-P04_08 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P05_01" . ; echo "EDITRC 16-P05_01 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P05_02" . ; echo "EDITRC 16-P05_02 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P05_03" . ; echo "EDITRC 16-P05_03 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P05_04" . ; echo "EDITRC 16-P05_04 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P05_05" . ; echo "EDITRC 16-P05_05 $?"
echo "=== LINE 16-P05_06: git add ."
git add .
echo "=== EXIT 16-P05_06: $?"
echo "=== LINE 16-P05_07: git commit -m 'Test the orders and the report'"
git commit -m "Test the orders and the report"
echo "=== EXIT 16-P05_07: $?"
echo "=== LINE 16-P05_08: python -m pytest -q"
python -m pytest -q
echo "=== EXIT 16-P05_08: $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P08_01" . ; echo "EDITRC 16-P08_01 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P08_02" . ; echo "EDITRC 16-P08_02 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P08_03" . ; echo "EDITRC 16-P08_03 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P08_04" . ; echo "EDITRC 16-P08_04 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P08_05" . ; echo "EDITRC 16-P08_05 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P08_06" . ; echo "EDITRC 16-P08_06 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P08_07" . ; echo "EDITRC 16-P08_07 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P08_08" . ; echo "EDITRC 16-P08_08 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P08_09" . ; echo "EDITRC 16-P08_09 $?"
echo "=== LINE 16-P08_10: git commit -m 'Explain how to run it'"
git commit -m "Explain how to run it"
echo "=== EXIT 16-P08_10: $?"
echo "=== LINE 16-P09_01: git clone day-report stranger"
git clone day-report stranger
echo "=== EXIT 16-P09_01: $?"
echo "=== LINE 16-P09_02: cd stranger"
cd stranger
echo "=== EXIT 16-P09_02: $?"
echo "=== LINE 16-P09_03: cat README.md"
cat README.md
echo "=== EXIT 16-P09_03: $?"
echo "=== LINE 16-P09_05: python -m venv .venv"
python -m venv .venv
echo "=== EXIT 16-P09_05: $?"
echo "=== LINE 16-P09_06: source .venv/Scripts/activate"
source .venv/Scripts/activate
echo "=== EXIT 16-P09_06: $?"
echo "=== LINE 16-P09_07: python -m pip install -r requirements.txt -e ."
python -m pip install -r requirements.txt -e .
echo "=== EXIT 16-P09_07: $?"
echo "=== LINE 16-P09_08: day-report data/orders.csv"
day-report data/orders.csv
echo "=== EXIT 16-P09_08: $?"
echo "=== LINE 16-P09_09: python -m pytest"
python -m pytest
echo "=== EXIT 16-P09_09: $?"
echo "=== LINE 16-P11_01: python measure.py"
python measure.py
echo "=== EXIT 16-P11_01: $?"
echo "=== LINE 16-P13_01: git switch -c batches"
git switch -c batches
echo "=== EXIT 16-P13_01: $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P13_02" . ; echo "EDITRC 16-P13_02 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P13_03" . ; echo "EDITRC 16-P13_03 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P13_04" . ; echo "EDITRC 16-P13_04 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P13_05" . ; echo "EDITRC 16-P13_05 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P13_06" . ; echo "EDITRC 16-P13_06 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P13_07" . ; echo "EDITRC 16-P13_07 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P13_08" . ; echo "EDITRC 16-P13_08 $?"
echo "=== LINE 16-P14_01: python measure.py"
python measure.py
echo "=== EXIT 16-P14_01: $?"
echo "=== LINE 16-P14_03: git add ."
git add .
echo "=== EXIT 16-P14_03: $?"
echo "=== LINE 16-P14_04: git commit -m 'Count the orders in batches'"
git commit -m "Count the orders in batches"
echo "=== EXIT 16-P14_04: $?"
echo "=== LINE 16-P14_05: git switch main"
git switch main
echo "=== EXIT 16-P14_05: $?"
echo "=== LINE 16-P14_06: git merge batches"
git merge batches
echo "=== EXIT 16-P14_06: $?"
python ../camera_app.py 2; echo "CAMERA 2 rc=$?"
echo "=== LINE 16-P18_01: python ../check_app.py --part 2"
python ../check_app.py --part 2
echo "=== EXIT 16-P18_01: $?"
echo "=== LINE 16-P18_03: git add ."
git add .
echo "=== EXIT 16-P18_03: $?"
echo "=== LINE 16-P18_04: git commit -m 'Report one region and explain the parts'"
git commit -m "Report one region and explain the parts"
echo "=== EXIT 16-P18_04: $?"
echo "=== LINE 16-P18_05: python ../check_app.py --part 2"
python ../check_app.py --part 2
echo "=== EXIT 16-P18_05: $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P19_01" . ; echo "EDITRC 16-P19_01 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P19_02" . ; echo "EDITRC 16-P19_02 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P19_03" . ; echo "EDITRC 16-P19_03 $?"
python "$RP/replay/edit.py" "out/BEATSET-L16P2.json" "16-P19_04" . ; echo "EDITRC 16-P19_04 $?"
echo "=== LINE 16-P19_05: git add ."
git add .
echo "=== EXIT 16-P19_05: $?"
echo "=== LINE 16-P19_06: git commit -m 'Test a city with no region'"
git commit -m "Test a city with no region"
echo "=== EXIT 16-P19_06: $?"
echo "=== LINE 16-P19_07: python ../check_app.py --part 2"
python ../check_app.py --part 2
echo "=== EXIT 16-P19_07: $?"
echo "=== LINE 16-P19_09: python -m pytest -q"
python -m pytest -q
echo "=== EXIT 16-P19_09: $?"
echo "=== P2 END"