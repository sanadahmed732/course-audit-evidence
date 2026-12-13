@echo off
rem =====================================================================
rem  Lectures 03 and 11 - Windows console capture, second pass.
rem  03 runs in C:\course, which is where lessons 04 and 05 tell the learner
rem  to work; 11 runs in C:\shipment\l11. Python is pinned to 3.13.17.
rem =====================================================================
setlocal enableextensions
chcp 65001 >nul
set "REPO=%CD%"
set "BASE=C:\shipment"
if not exist "%BASE%" mkdir "%BASE%"
if not exist "C:\course" mkdir "C:\course"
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
echo ---- PY_PYTHON
echo %PY_PYTHON%
echo ---- where py
where py
echo ---- py --version
py --version

echo.
echo ==== fixtures and sheets ====
python "%REPO%\make-fixtures.py" "%BASE%"

echo.
echo ==== pywinpty ====
python -m pip install --disable-pip-version-check pywinpty

call :runlecture l03 "C:\course"
call :runlecture l11 "%BASE%\l11"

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
