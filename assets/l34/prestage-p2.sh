#!/bin/bash
# prestage-p2.sh - what part one of lecture 34 leaves behind, rebuilt off camera for part two.
# A clean machine on every run, so part two inherits nothing: this replays part one - the project,
# its git history, the two databases, the four edits part one typed, and the runs that fill
# payments_house - in the order of the kit run-log.
set -u
R='/d/a/course-audit-evidence/course-audit-evidence'
echo "PRESTAGE-L34P2 start"
bash "$R/assets/l34/prestage-pg.sh" || exit 1
# prestage-pg.sh exports PATH inside its own shell, so the binaries are not on PATH here:
# the first run of this script died on `psql: command not found` at the first CREATE DATABASE.
PGBIN=''
for d in /c/Users/runneradmin/pgsql/bin /c/pg18/pgsql/bin '/c/Program Files/PostgreSQL/18/bin'; do
  [ -x "$d/psql.exe" ] && { PGBIN="$d"; break; }
done
[ -n "$PGBIN" ] || { echo "PRESTAGE-L34 NO-PSQL-BIN"; exit 1; }
export PATH="/c/vscode/bin:$PGBIN:$PATH"
psql --version || exit 1
# the shim /c/vscode/bin/python is the interpreter pip installed into; the runner's own
# python is a different one and has no sqlalchemy (run 52585264174 died there).
python -c "import sqlalchemy, psycopg" || { echo "PRESTAGE-L34 WRONG-PYTHON $(command -v python)"; exit 1; }
mkdir -p /c/course/34 || exit 1
cp "$R/assets/l34/camera_payments.py" "$R/assets/l34/check_payments.py" "$R/assets/l34/start_payments.py" /c/course/34/ || exit 1
cd /c/course/34 && python start_payments.py || exit 1
cd /c/course/34/shop-payments || exit 1
git init -q -b main || exit 1
git add . >/dev/null || exit 1
git commit -q --allow-empty -m "Start the project of the payments" || exit 1
. /c/course/17/shop-db/pg.env || exit 1
psql -d postgres -q -f databases.sql || exit 1
python - <<'PY' || exit 1
import io
def lines(p):
    return io.open(p, encoding="utf-8", newline="\n").read().split("\n")
def save(p, ls):
    io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(ls))
ls = lines("first.py")
ls += ["with source.connect() as connection:",
       "    print(connection.execute(COUNT).scalar())"]
save("first.py", ls)
ls = lines("engines.py")
ls.insert(11, "    connect_args=READ_ONLY,")
save("engines.py", ls)
ls = lines("ask.py")
ls[8] = 'values = {"method": method}'
ls[12] = "WHERE method = :method"
save("ask.py", ls)
ls = lines("move.py")
ls[16:16] = ["        writing.execute(WRITE, rows)", "        writing.commit()"]
save("move.py", ls)
print("PRESTAGE-L34P2 edits done")
PY
python first.py || exit 1
python touch.py || exit 1
python ask.py cash || exit 1
python ask.py "cash' OR '1'='1" || exit 1
python race.py || exit 1
python move.py || exit 1
python compare.py || exit 1
python /c/course/34/camera_payments.py 1 || exit 1
git add . >/dev/null || exit 1
git commit -q --allow-empty -m "Read all rows" || exit 1
# no check here: part one ends with transfers.py at 1000 rows, and check_payments.py 1
# expects 2600 - that check belongs inside a part-two page (Main, 20:38).
# part two opens transfers.py and test_transfers.py, and the kit's setup note says both are
# "written by camera_payments.py 2" before recording (cue 34-P16). Without this the harness
# refuses the page with EDITOR-OPEN-MISSING.
cd /c/course/34/shop-payments || exit 1
python /c/course/34/camera_payments.py 2 || exit 1
[ -f test_transfers.py ] || { echo "PRESTAGE-L34P2 NO-TEST-TRANSFERS"; exit 1; }
[ -f transfers.py ] || { echo "PRESTAGE-L34P2 NO-TRANSFERS"; exit 1; }
{
  echo "app=$(psql -d payments_app -tAc 'SELECT count(*) FROM app.payments')"
  echo "house=$(psql -d payments_house -tAc 'SELECT count(*) FROM house.payments')"
  echo "git=$(git log --oneline | wc -l) files=$(ls -1 | wc -l)"
} | tee "$R/out/prestage-l34p2-proof.txt"
echo "PRESTAGE-L34P2 done"
