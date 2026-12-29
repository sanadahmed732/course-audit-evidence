#!/usr/bin/env bash
# Bring PostgreSQL 18 up as a Windows *service*.
# A server started as a child of this step stays attached to the filmed console and the harness
# then never sees the step finish (runs 52444545640, 52483864455, 52497635986). A service is
# owned by services.exe, so nothing here outlives the step as its child.
set -u
R='/d/a/course-audit-evidence/course-audit-evidence/assets/l17'
RW='D:\a\course-audit-evidence\course-audit-evidence\assets\l17'
LOG='/c/pg-prestage.log'

# 1. fetch + unpack + initdb, detached, no server started by that script
powershell -NoProfile -Command "Start-Process -FilePath 'powershell' -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','$RW\l17-prepare.ps1' -WindowStyle Hidden -RedirectStandardOutput 'C:\pg-prep.out' -RedirectStandardError 'C:\pg-prep.err'"
echo "PG-PREP launched"
for i in $(seq 1 180); do
  [ -f '/c/pg-bin.txt' ] && [ -f '/c/Users/runneradmin/pg18/PG_VERSION' ] && break
  sleep 5
done
if [ ! -f '/c/pg-bin.txt' ]; then
  echo '--- pg-prep.out'; tail -30 /c/pg-prep.out 2>/dev/null
  echo '--- pg-prep.err'; tail -20 /c/pg-prep.err 2>/dev/null
  echo '--- pg-prestage.log'; tail -40 "$LOG" 2>/dev/null
  echo 'PG-UP FAILED: prepare did not finish (no pg-bin.txt)'; exit 1
fi
echo "PG-DATA ready after $((i*5))s"

# 2. register and start the service
BINW=$(tr -d '\r' < /c/pg-bin.txt 2>/dev/null)
BINU=$(echo "$BINW" | sed 's|\\|/|g; s|^C:|/c|')
echo "PG-BIN $BINU"
PGCTL="$BINU/pg_ctl.exe"
case "$BINU" in *pg18*|*/18/*|*/18) : ;; *) echo "PG-UP FAILED: binaries are not 18 ($BINU)"; exit 1 ;; esac
[ -x "$PGCTL" ] || { echo "PG-UP FAILED: no pg_ctl at $PGCTL"; exit 1; }
"$PGCTL" register -N pg18 -D 'C:\Users\runneradmin\pg18' -S auto -o '-p 5432' 2>&1 | tail -3
net start pg18 2>&1 | tail -3

# 3. wait for the server, print what it really is
PSQL="$BINU/psql.exe"
up=0
for i in $(seq 1 60); do
  if "$PSQL" -h 127.0.0.1 -U postgres -p 5432 -w -tAc 'select 1' >/dev/null 2>&1; then
    echo "PG-UP after $((i*5))s"; up=1; break
  fi
  sleep 5
done
echo '--- pg-prestage.log'; tail -30 "$LOG" 2>/dev/null
[ "$up" = 1 ] || { echo 'PG-UP FAILED: no server on 5432'; exit 1; }
v=$("$PSQL" -h 127.0.0.1 -U postgres -p 5432 -w -tAc 'select version()')
echo "SERVER: $v"
case "$v" in *18.*) echo 'PG-UP READY 18' ;; *) echo 'PG-UP FAILED: server is not 18'; exit 1 ;; esac
