#!/usr/bin/env bash
# Bring PostgreSQL up without ever holding the harness step's stdout:
# the setup script runs detached, this step only polls for the server and prints the log.
R='/d/a/course-audit-evidence/course-audit-evidence/assets/l17'
# powershell.exe needs a Windows path, not the Git Bash one
RW='D:\a\course-audit-evidence\course-audit-evidence\assets\l17'
powershell -NoProfile -Command "Start-Process -FilePath 'powershell' -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','$RW\l17-pgsql.ps1' -WindowStyle Hidden -RedirectStandardOutput 'C:\pg-boot.out' -RedirectStandardError 'C:\pg-boot.err'"
echo "PG-UP launched"
PSQL='/c/pg18/pgsql/bin/psql.exe'
[ -x "$PSQL" ] || PSQL='/c/Program Files/PostgreSQL/18/bin/psql.exe'
up=0
for i in $(seq 1 180); do
  if "$PSQL" -h 127.0.0.1 -U postgres -p 5432 -w -tAc 'select 1' >/dev/null 2>&1; then
    echo "PG-UP after $((i*5))s via $PSQL"; up=1; break
  fi
  sleep 5
done
echo "--- pg-boot.out"; tail -30 /c/pg-boot.out 2>/dev/null
echo "--- pg-boot.err"; tail -10 /c/pg-boot.err 2>/dev/null
echo "--- pg-prestage.log"; tail -40 /c/course-audit-evidence/course-audit-evidence/out/pg-prestage.log 2>/dev/null
[ "$up" = 1 ] || { echo 'PG-UP FAILED: no server on 5432'; exit 1; }
v=$("$PSQL" -h 127.0.0.1 -U postgres -p 5432 -w -tAc 'select version()')
echo "SERVER: $v"
case "$v" in *18.*) echo 'PG-UP READY 18' ;; *) echo 'PG-UP FAILED: server is not 18'; exit 1 ;; esac
