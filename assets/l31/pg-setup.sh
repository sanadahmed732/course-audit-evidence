#!/bin/bash
# pg-setup-31.sh - the PostgreSQL 18.7 server the take films, built off camera.
#
# The paths and the values are lecture seventeen's, not invented here:
#   binaries  /c/pg18/pgsql/bin      (the course prep unpacks the 18.7-4 zip into C:\pg18)
#   data dir  C:\Users\runneradmin\pg18
#   role      postgres, trust authentication, password not-a-real-password
# Lecture 31 makes its own database on camera (cue 3: psql -c "CREATE DATABASE design"), and that
# bare psql lands in PGDATABASE from pg.env, so a database with that name has to exist here.
set -u
ZIP_URL='https://get.enterprisedb.com/postgresql/postgresql-18.7-4-windows-x64-binaries.zip'
SHA_URL='https://get.enterprisedb.com/postgresql/postgresql-18.7-4-windows-x64-binaries.zip.sha256'
ROOT='/c/pg18/pgsql'
DATA='/c/Users/runneradmin/pg18'
echo "PG-SETUP31 start"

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
    print('PG-SETUP31 checksum page not fetched:', exc)
if want and want != sha:
    raise SystemExit('checksum mismatch: page says %s, file is %s' % (want, sha))
print('PG-SETUP31 zip sha=%s expected=%s' % (sha, want))
zipfile.ZipFile(io.BytesIO(data)).extractall(r'C:\pg18')
PY
fi
if [ ! -x "$ROOT/bin/psql.exe" ]; then echo "PG-SETUP31 extract produced no psql"; exit 1; fi
"$ROOT/bin/psql.exe" --version || exit 1

if [ ! -d "$DATA" ]; then
  "$ROOT/bin/initdb.exe" -D "$DATA" -U postgres -A trust -E UTF8 >/dev/null || { echo "PG-SETUP31 initdb failed"; exit 1; }
  echo "PG-SETUP31 initdb rc=0"
fi
"$ROOT/bin/pg_ctl.exe" -D "$DATA" -o "-p 5432" -l "$DATA/server.log" start >/dev/null 2>&1
for i in $(seq 1 30); do
  "$ROOT/bin/pg_isready.exe" -h 127.0.0.1 -p 5432 >/dev/null 2>&1 && break
  sleep 1
done
"$ROOT/bin/pg_isready.exe" -h 127.0.0.1 -p 5432 || { echo "PG-SETUP31 server did not come up"; exit 1; }

PSQL="$ROOT/bin/psql.exe"
export PGHOST=127.0.0.1 PGPORT=5432 PGUSER=postgres
"$PSQL" -tAc "SELECT 1 FROM pg_database WHERE datname='shop'" | grep -q 1 || \
  "$PSQL" -c "CREATE DATABASE shop" >/dev/null || { echo "PG-SETUP31 database failed"; exit 1; }
echo "PG-SETUP31 database shop ready (role postgres, trust)"
echo "PG-SETUP31 done"
