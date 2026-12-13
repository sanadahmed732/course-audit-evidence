@echo off
rem =====================================================================
rem  Pure-Python lectures 06, 07, 08, 11 - Windows console capture (03 already captured).
rem  One continuous cmd session per lecture, in cut order, driven through
rem  ConPTY so the transcript carries the real prompt, banner and echo.
rem  Python is pinned to 3.13.17 by the workflow, as in the 04/05 runs.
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
echo ---- PY_PYTHON
echo %PY_PYTHON%
echo ---- where py
where py
echo ---- py --version
py --version
echo ---- set PATH
set PATH

echo.
echo ==== fixtures and sheets ====
python "%REPO%\make-fixtures.py" "%BASE%"

echo.
echo ==== pywinpty ====
python -m pip install --disable-pip-version-check pywinpty

for %%L in (l06 l07 l08 l11) do (
  echo.
  echo =====================================================================
  echo LECTURE %%L
  echo =====================================================================
  python "%REPO%\conpty-capture.py" --script "%BASE%\sheets\%%L-console.txt" --workdir "%BASE%\%%L" --out "%BASE%\%%L-transcript.txt"
  echo ---- rendered transcript for %%L:
  type "%BASE%\%%L-transcript.clean.txt"
)
echo.
echo ==== end of batch ====
exit /b 0
