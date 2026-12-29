#!/bin/bash
# pg-setup.sh - a real PostgreSQL server for the lecture 20 take, built off camera.
#
# Runs from a prestage line, which the harness executes in Git Bash, so this is bash and not
# PowerShell: the PowerShell path died on the runner with "Get-FileHash : ObjectNotFound".
# Learned from the lectures 17-19 lines: extract with python zipfile (no unzip on the runner),
# never put the cluster at the root of C: (pg_ctl throws Access is denied), and make the cluster
# with initdb -A trust because the image's own server rejects the kit's password.
set -u
ZIP_URL='https://sbp.enterprisedb.com/getfile.jsp?fileid=1260821'
SHA_URL='https://get.enterprisedb.com/postgresql/postgresql-19.0-4-windows-x64-binaries.zip.sha256'
ROOT='/c/Users/runneradmin/pgsql'
DATA='/c/Users/runneradmin/pg20'
ASSETS='/d/a/course-audit-evidence/course-audit-evidence/assets/l20'
echo "PG-SETUP start"

if [ ! -x "$ROOT/bin/psql.exe" ]; then
  python - "$ZIP_URL" "$SHA_URL" <<'PY'
import hashlib, io, sys, urllib.request, zipfile
url, shaurl = sys.argv[1], sys.argv[2]
data = urllib.request.urlopen(url, timeout=300).read()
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

if [ ! -x "$ROOT/bin/psql.exe" ]; then echo "PG-SETUP extract produced no psql"; exit 1; fi
"$ROOT/bin/psql.exe" --version || exit 1

export PATH="$PATH:$ROOT/bin"

if [ ! -f "$DATA/PG_VERSION" ]; then
  "$ROOT/bin/initdb.exe" -A trust -U postgres -D "$DATA" -E UTF8 --locale=C >/dev/null 2>&1
  rc=$?; echo "PG-SETUP initdb rc=$rc"; [ $rc -ne 0 ] && exit 1
fi

"$ROOT/bin/pg_ctl.exe" -D "$DATA" -l "$DATA/server.log" -o '"-p 5432"' -w start >/dev/null 2>&1
rc=$?; echo "PG-SETUP pg_ctl rc=$rc"; [ $rc -ne 0 ] && { tail -20 "$DATA/server.log"; exit 1; }

export PGHOST=localhost PGPORT=5432 PGUSER=postgres
PSQL="$ROOT/bin/psql.exe"

exists=$("$PSQL" -tAc "SELECT 1 FROM pg_database WHERE datname='shop'" | tr -d '[:space:]')
if [ "$exists" != "1" ]; then
  "$PSQL" -c 'CREATE DATABASE shop' >/dev/null || exit 1
  echo "PG-SETUP database shop created"
fi

has=$("$PSQL" -d shop -tAc "SELECT 1 FROM information_schema.schemata WHERE schema_name='sales'" | tr -d '[:space:]')
if [ "$has" != "1" ]; then
  for f in shop-schema.sql fill.sql payments.sql; do
    "$PSQL" -v ON_ERROR_STOP=1 -d shop -f "$ASSETS/$f" >/dev/null || { echo "PG-SETUP failed on $f"; exit 1; }
  done
  echo "PG-SETUP data loaded"
fi

"$PSQL" -d shop -tAc "SELECT (SELECT count(*) FROM sales.orders) || ' orders, ' || (SELECT count(*) FROM sales.customers) || ' customers, ' || (SELECT count(*) FROM sales.payments) || ' payments'"
echo "PG-SETUP ready"
