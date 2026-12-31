set +e
RP="$(pwd)"
export RP
echo "=== REPLAY2 START $(date -u +%H:%M:%S) pwd=$RP"
PYEXE="/c/Users/runneradmin/AppData/Local/Programs/Python/Python31411-Capture/python.exe"
[ -x "$PYEXE" ] || PYEXE="/c/Users/runneradmin/AppData/Local/Programs/Python/Python31411-Capture/python"
"$PYEXE" --version; echo "=== PYEXE rc=$? path=$PYEXE"
T=/c/course/16
rm -rf /c/course; mkdir -p "$T"
cp assets/l16/start_app.py assets/l16/check_app.py assets/l16/camera_app.py "$T/"
ls "$T"; echo "=== STAGED rc=$?"
cd "$T" || { echo "=== CWD-MISSING $T"; exit 2; }
echo "=== ---- PART ONE (the beatset builds the tree) ----"
bash "$RP/replay/replay-p1.sh"
echo "=== ---- CHECKERS ----"
cd "$T/day-report" 2>/dev/null || echo "=== NO day-report"
python ../check_app.py --part 1; echo "=== CHECK_P1 rc=$?"
python -m pytest -q; echo "=== PYTEST rc=$?"
git log --oneline; echo "=== GITLOG rc=$?"
git status --short | head -5
echo "=== REPLAY2 END $(date -u +%H:%M:%S)"
