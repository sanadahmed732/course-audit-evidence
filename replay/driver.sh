set +e
RP="$(pwd)"
export RP
echo "=== REPLAY START $(date -u +%H:%M:%S) pwd=$RP"
T=/c/de-course/16
rm -rf "$T"; mkdir -p "$T"
cp assets/l16/start_app.py assets/l16/check_app.py assets/l16/camera_app.py "$T/"
cd "$T" || { echo "=== CWD-MISSING $T"; exit 2; }
python --version
python start_app.py; echo "=== START_APP rc=$?"
cd day-report || { echo "=== CWD-MISSING day-report"; exit 2; }
mkdir -p src/day_report
mv parts/*.py src/day_report/
mv parts/pyproject.toml .
rmdir parts
python -m venv .venv; echo "=== VENV rc=$?"
source .venv/Scripts/activate; echo "=== ACTIVATE rc=$? python=$(which python)"
python -m pip install -q -r needs.txt; echo "=== NEEDS rc=$?"
python -m pip install -q -e .; echo "=== INSTALL rc=$?"
git init -q -b main; git add -A; git -c user.email=a@b -c user.name=a commit -qm "part one tree"; echo "=== GITINIT rc=$?"
echo "=== ---- PART ONE ----"
bash "$RP/replay-p1.sh"
echo "=== ---- PART TWO ----"
bash "$RP/replay-p2.sh"
echo "=== ---- CHECKERS ----"
python ../check_app.py --part 1; echo "=== CHECK_P1 rc=$?"
python ../check_app.py --part 2; echo "=== CHECK_P2 rc=$?"
python -m pytest -q; echo "=== PYTEST rc=$?"
echo "=== REPLAY END $(date -u +%H:%M:%S)"
