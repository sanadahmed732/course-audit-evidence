#!/bin/bash
# prestage-pg.sh - a real PostgreSQL server for a take, built off camera, and the two shims
# the filmed shell needs. Written after four runs (29/1, 29/2, 34/1, 34/2) died in prestage
# with rc=127: their psql shim pointed at /c/Program Files/PostgreSQL/18/bin/psql.exe, which
# only exists if l17-prepare.ps1 has run, and nothing had installed PostgreSQL at all.
set -u
ZIP_URL='https://sbp.enterprisedb.com/getfile.jsp?fileid=1260725'
ROOT='/c/Users/runneradmin/pgsql'
DATA='/c/Users/runneradmin/pgdata'
echo "PRESTAGE-PG start"

if [ ! -x "$ROOT/bin/psql.exe" ]; then
  python - "$ZIP_URL" <<'PY'
import io, sys, urllib.request, zipfile
data = urllib.request.urlopen(sys.argv[1], timeout=600).read()
zipfile.ZipFile(io.BytesIO(data)).extractall(r'C:\Users\runneradmin')
print('PRESTAGE-PG zip extracted')
PY
fi
# the binaries may already be on the machine under another path (the junction only appears when
# l17-prepare.ps1 runs). Probe in Main's order and keep the first that has psql.exe.
BIN=''
for d in "$ROOT/bin" /c/pg18/pgsql/bin '/c/Program Files/PostgreSQL/18/bin' '/c/Program Files/PostgreSQL/18'; do
  [ -x "$d/psql.exe" ] && { BIN="$d"; break; }
done
[ -n "$BIN" ] || { echo "PRESTAGE-PG NO-BINARIES"; exit 1; }
echo "PRESTAGE-PG binaries=$BIN"

if [ ! -f "$DATA/PG_VERSION" ]; then
  "$ROOT/bin/initdb.exe" -A trust -U postgres -D "$DATA" -E UTF8 --locale=C >/dev/null 2>&1
  echo "PRESTAGE-PG initdb rc=$?"
  [ -f "$DATA/PG_VERSION" ] || { echo "PRESTAGE-PG NO-DATA"; exit 1; }
fi
"$ROOT/bin/pg_ctl.exe" -D "$DATA" -l "$DATA/server.log" -o '"-p 5432"' -w start >/dev/null 2>&1
echo "PRESTAGE-PG pg_ctl rc=$?"
"$ROOT/bin/psql.exe" -h 127.0.0.1 -U postgres -d postgres -tAc 'SELECT 1' | grep -q 1 || {
  echo "PRESTAGE-PG SERVER-NOT-ANSWERING"; tail -20 "$DATA/server.log"; exit 1; }
export PATH="$BIN:$PATH"
psql --version || exit 1

# the pg.env the pages source on camera: every value, nothing inherited from lecture 17
mkdir -p /c/course/17/shop-db
cat > /c/course/17/shop-db/pg.env <<'ENV'
export PGHOST=127.0.0.1
export PGPORT=5432
export PGUSER=postgres
export PGPASSWORD=not-a-real-password
export PGDATABASE=shop
ENV
. /c/course/17/shop-db/pg.env
psql -d postgres -tAc 'SELECT 1' >/dev/null || { echo "PRESTAGE-PG ENV-NOT-WORKING"; exit 1; }

# the filmed shell has /c/vscode/bin first on PATH (the harness writes that into .rc)
mkdir -p /c/vscode/bin
PY='/c/Users/runneradmin/AppData/Local/Programs/Python/Python31411-Capture/python.exe'
[ -x "$PY" ] || { echo "PRESTAGE-PG NO-PYTHON $PY"; exit 1; }
printf '#!/bin/bash\nexec "%s" "$@"\n' "$PY" > /c/vscode/bin/python
printf '#!/bin/bash\nexec "%s" "$@"\n' "$BIN/psql.exe" > /c/vscode/bin/psql
chmod +x /c/vscode/bin/python /c/vscode/bin/psql
/c/vscode/bin/python --version || exit 1
/c/vscode/bin/psql --version || exit 1
# what the lecture's own scripts import on camera
"$PY" -m pip install --quiet --disable-pip-version-check 'psycopg[binary]' sqlalchemy pytest duckdb==2.0.1 || {
  echo "PRESTAGE-PG PIP-FAILED"; exit 1; }
"$PY" -c 'import psycopg, sqlalchemy, pytest, duckdb; print("PRESTAGE-PG pkgs", sqlalchemy.__version__, duckdb.__version__)' || exit 1
# the kit's camera_*.py scripts run git (init, add, commit) on camera, and a fresh runner has no
# identity: run 52565571868 died at cue 14 setup with "Author identity unknown" from camera_spec.py.
git config --global user.name "Ahmed Sanad" || exit 1
git config --global user.email "sanadahmed732@users.noreply.github.com" || exit 1
git config --global init.defaultBranch main || exit 1
echo "PRESTAGE-PG git=$(git config --global user.name) <$(git config --global user.email)>"
echo "PRESTAGE-PG done"
