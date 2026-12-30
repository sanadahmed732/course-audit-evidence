#!/bin/bash
# pg-setup.sh - PostgreSQL 18.7 for the lecture 26 take, built off camera.
# The star database is made on camera (psql -c "CREATE DATABASE star"), so this only has to bring
# the server up, create the role the pages connect as, and prove the version the kit prints.
set -u
ZIP_URL='https://sbp.enterprisedb.com/getfile.jsp?fileid=1260725'
SHA_URL='https://get.enterprisedb.com/postgresql/postgresql-18.7-2-windows-x64-binaries.zip.sha256'
ROOT='/c/Users/runneradmin/pgsql'
DATA='/c/Users/runneradmin/pg26'
echo "PG-SETUP start"
if [ ! -x "$ROOT/bin/psql.exe" ]; then
  python - "$ZIP_URL" "$SHA_URL" <<'PY'
import hashlib, io, sys, urllib.request, zipfile
url, shaurl = sys.argv[1], sys.argv[2]
data = urllib.request.urlopen(url, timeout=600).read()
sha = hashlib.sha256(data).hexdigest()
want = ''
try:
    want = urllib.request.urlopen(shaurl, timeout=60).read().split()[0].decode().strip().lower()
except Exception as exc:
    print('PG-SETUP checksum page not fetched:', exc)
if want and want != sha:
    raise SystemExit('checksum mismatch: page says %s, file is %s' % (want, sha))
print('PG-SETUP zip sha=%s expected=%s' % (sha, want))
zipfile.ZipFile(io.BytesIO(data)).extractall(r'C:\Users\runneradmin')
PY
fi
[ -x "$ROOT/bin/psql.exe" ] || { echo "PG-SETUP no psql"; exit 1; }
"$ROOT/bin/psql.exe" --version || exit 1
export PATH="$PATH:$ROOT/bin"
if [ ! -f "$DATA/PG_VERSION" ]; then
  "$ROOT/bin/initdb.exe" -A trust -U postgres -D "$DATA" -E UTF8 --locale=C >/dev/null 2>&1
  rc=$?; echo "PG-SETUP initdb rc=$rc"; [ $rc -ne 0 ] && exit 1
fi
"$ROOT/bin/pg_ctl.exe" -D "$DATA" -l "$DATA/server.log" -o '"-p 5432"' -w start >/dev/null 2>&1
rc=$?; echo "PG-SETUP pg_ctl rc=$rc"; [ $rc -ne 0 ] && { tail -20 "$DATA/server.log"; exit 1; }
export PGHOST=127.0.0.1 PGPORT=5432 PGUSER=postgres
PSQL="$ROOT/bin/psql.exe"
"$PSQL" -tAc "SELECT 1 FROM pg_roles WHERE rolname='shop'" | grep -q 1 || \
  "$PSQL" -c "CREATE ROLE shop LOGIN PASSWORD 'not-a-real-password' CREATEDB" >/dev/null || exit 1
v=$(PGPASSWORD=not-a-real-password "$PSQL" -h 127.0.0.1 -U shop -d postgres -tAc "SHOW server_version" | tr -d '[:space:]')
echo "PG-SETUP server_version=$v"
case "$v" in 18.7*) ;; *) echo "PG-SETUP VERSION-DIFFERENT: stop before recording"; exit 1;; esac
git config --global user.name "course-student"
git config --global user.email "course-student@users.noreply.github.com"
git config --global init.defaultBranch main
echo "PG-SETUP done"
