set +e
RP="$(pwd)"
export RP
echo "=== REPLAY START $(date -u +%H:%M:%S) pwd=$RP"
PYEXE="/c/Users/runneradmin/AppData/Local/Programs/Python/Python31411-Capture/python.exe"
[ -x "$PYEXE" ] || PYEXE="/c/Users/runneradmin/AppData/Local/Programs/Python/Python31411-Capture/python"
"$PYEXE" --version; echo "=== PYEXE rc=$? path=$PYEXE"
bash "$RP/replay/replay-p1.sh"
echo "=== ---- CHECKERS ----"
cd /c/course/16/day-report 2>/dev/null || echo "=== NO day-report"
export PATH="/c/vscode/bin:$PATH"
source .venv/Scripts/activate 2>/dev/null
echo "=== FINAL python=$(command -v python) $(python --version 2>&1)"
python ../check_app.py --part 1; echo "=== CHECK_P1 rc=$?"
python -m pytest -q; echo "=== PYTEST rc=$?"
git log --oneline; echo "=== GITLOG rc=$?"
git status --short | head -5
echo "=== REPLAY END $(date -u +%H:%M:%S)"
