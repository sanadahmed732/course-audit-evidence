@echo off
rem =====================================================================
rem  Data lectures 14, 13, 18 and 20 - Windows console capture.
rem  sqlite3 comes from sqlite.org's own current win-x64 tools build, unpacked
rem  to C:\tools\sqlite and put on PATH for this run only. No package manager,
rem  no version named in advance. Python is pinned to 3.13.17 by the workflow.
rem =====================================================================
setlocal enableextensions
chcp 65001 >nul
set "REPO=%CD%"
set "BASE=C:\shipment"
if not exist "%BASE%" mkdir "%BASE%"
set "PY_PYTHON=3.13"
set "PYTHON_BASIC_REPL=1"

echo ==== batch block 0 ====
echo ---- ver
ver
echo ---- ComSpec
echo %ComSpec%
echo ---- where python
where python
echo ---- python --version
python --version
echo ---- where py
where py
echo ---- py --version
py --version
echo ---- where sqlite3 before install
where sqlite3
echo ---- sqlite3 --version before install
sqlite3 --version

echo.
echo ==== sqlite3 from sqlite.org ====
powershell -NoProfile -ExecutionPolicy Bypass -File "%REPO%\get-sqlite.ps1"
if errorlevel 1 (
  echo SQLITE STEP FAILED - stopping
  exit /b 1
)
set "PATH=C:\tools\sqlite;%PATH%"
echo ---- where sqlite3 after install
where sqlite3
echo ---- sqlite3 --version after install
sqlite3 --version

echo.
echo ==== fixtures and sheets ====
python "%REPO%\make-fixtures.py" "%BASE%"

echo.
echo ==== pywinpty ====
python -m pip install --disable-pip-version-check pywinpty

call :runlecture l14 "%BASE%\l14"
call :runlecture l13 "%BASE%\l13"
call :runlecture l18-20 "%BASE%\l18-20"

echo.
echo ==== end of batch ====
exit /b 0

:runlecture
echo.
echo =====================================================================
echo LECTURE %~1 in %~2
echo =====================================================================
python "%REPO%\conpty-capture.py" --script "%BASE%\sheets\%~1-console.txt" --workdir "%~2" --out "%BASE%\%~1-transcript.txt"
echo ---- rendered transcript for %~1:
type "%BASE%\%~1-transcript.clean.txt"
exit /b 0
