@echo off
rem =====================================================================
rem  Installs psql from the official PostgreSQL Windows binaries zip, then
rem  hands off to batch-sqlite.bat so lectures 14, 13, 18 and 20 run with
rem  both sqlite3 and psql on PATH. get-pgsql.ps1 also writes the resolved
rem  version/url/bytes/sha256 line into the job log.
rem =====================================================================
setlocal enableextensions
chcp 65001 >nul
set "REPO=%CD%"


echo ==== psql from the PostgreSQL binaries page (EDB) ====
powershell -NoProfile -ExecutionPolicy Bypass -File "%REPO%\get-pgsql.ps1"
if errorlevel 1 (
  echo PGSQL STEP FAILED - stopping
  exit /b 1
)
set "PATH=C:\tools\pgsql\bin;%PATH%"
echo ---- where psql after install
where psql
echo ---- psql --version after install
psql --version


echo.
echo ==== handing off to batch-sqlite.bat with psql on PATH ====
call "%REPO%\batch-sqlite.bat"
echo ==== batch-sqlite.bat returned %errorlevel% ====
exit /b %errorlevel%
