#!/bin/bash
# pg-setup.sh - a real PostgreSQL 18.7 server for the lecture 21 take, built off camera.
# 18.7 is pinned on purpose: check_rows.py prints SHOW server_version and the kit's screen
# says PostgreSQL 18.7. A different minor would film a different number.
set -u
ZIP_URL='https://sbp.enterprisedb.com/getfile.jsp?fileid=1260725'
SHA_URL='https://get.enterprisedb.com/postgresql/postgresql-18.7-2-windows-x64-binaries.zip.sha256'
ROOT='/c/Users/runneradmin/pgsql'
DATA='/c/Users/runneradmin/pg21'
ASSETS='/d/a/course-audit-evidence/course-audit-evidence/assets/l21'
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
if [ ! -x "$ROOT/bin/psql.exe" ]; then echo "PG-SETUP extract produced no psql"; exit 1; fi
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

exists=$("$PSQL" -tAc "SELECT 1 FROM pg_database WHERE datname='shop'" | tr -d '[:space:]')
if [ "$exists" != "1" ]; then
  "$PSQL" -c 'CREATE DATABASE shop' >/dev/null || exit 1
  echo "PG-SETUP database shop created"
fi
# the role the pages connect as: LOGIN with the kit's fake password, CREATEDB because
# check_rows.py builds a throwaway database, and CREATE on sales because feed.sql makes a table.
# It has to exist BEFORE the seed runs: seed-shop.sql ends with GRANT ... TO shop.
"$PSQL" -tAc "SELECT 1 FROM pg_roles WHERE rolname='shop'" | grep -q 1 || \
  "$PSQL" -c "CREATE ROLE shop LOGIN PASSWORD 'not-a-real-password' CREATEDB" >/dev/null || exit 1

has=$("$PSQL" -d shop -tAc "SELECT 1 FROM information_schema.schemata WHERE schema_name='sales'" | tr -d '[:space:]')
if [ "$has" != "1" ]; then
  if ! "$PSQL" -v ON_ERROR_STOP=1 -d shop -f "$ASSETS/seed-shop.sql" >/tmp/seed.out 2>&1; then
    echo "PG-SETUP failed on seed-shop.sql"; tail -20 /tmp/seed.out; exit 1
  fi
  echo "PG-SETUP seeded"
fi
"$PSQL" -d shop -c "GRANT ALL ON SCHEMA sales TO shop" >/dev/null || exit 1
"$PSQL" -d shop -c "GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA sales TO shop" >/dev/null || exit 1
"$PSQL" -d shop -c "ALTER DEFAULT PRIVILEGES IN SCHEMA sales GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO shop" >/dev/null || exit 1

# numbers the narration promises, checked before the camera turns
c=$(PGPASSWORD=not-a-real-password "$PSQL" -h 127.0.0.1 -U shop -d shop -tAc "SELECT count(*) FROM sales.customers" | tr -d '[:space:]')
o=$(PGPASSWORD=not-a-real-password "$PSQL" -h 127.0.0.1 -U shop -d shop -tAc "SELECT count(*) FROM sales.orders" | tr -d '[:space:]')
l=$(PGPASSWORD=not-a-real-password "$PSQL" -h 127.0.0.1 -U shop -d shop -tAc "SELECT count(*) FROM sales.lines" | tr -d '[:space:]')
s=$(PGPASSWORD=not-a-real-password "$PSQL" -h 127.0.0.1 -U shop -d shop -tAc "SELECT sum(amount) FROM sales.orders" | tr -d '[:space:]')
echo "PG-SETUP rows customers=$c orders=$o lines=$l total=$s"
if [ "$c" != "8" ] || [ "$o" != "12" ] || [ "$l" != "17" ] || [ "$s" != "4369.00" ]; then
  echo "PG-SETUP NUMBERS-DIFFERENT: stop before recording"; exit 1
fi
git config --global user.name "course-student"
git config --global user.email "course-student@users.noreply.github.com"
git config --global init.defaultBranch main
echo "PG-SETUP done"
