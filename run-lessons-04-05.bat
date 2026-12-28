@echo off
rem =====================================================================
rem  Lectures 04 and 05 - Windows verification, self-contained.
rem  Writes only its own test files under work0405\ and prints every command
rem  and its output to stdout, which the workflow captures in the job log.
rem  No artifacts, no cache, no network writes.
rem =====================================================================
setlocal enableextensions enabledelayedexpansion
chcp 65001 >nul
set "REPO=%CD%"
set "NEUTRAL=C:\shipment"
set "ROOT=%CD%\work0405"
if not exist "%NEUTRAL%" mkdir "%NEUTRAL%"
if not exist "%ROOT%" mkdir "%ROOT%"
if not exist "%ROOT%\04" mkdir "%ROOT%\04"
if not exist "%ROOT%\05" mkdir "%ROOT%\05"

echo =====================================================================
echo BLOCK 0 - provenance
echo =====================================================================
echo cwd=%CD%
ver
echo ComSpec=%ComSpec%
reg query "HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion" /v ProductName
reg query "HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion" /v InstallationType
reg query "HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion" /v DisplayVersion
reg query "HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion" /v CurrentBuild

echo.
echo =====================================================================
echo BLOCK 1 - interpreter and launcher, before any venv
echo =====================================================================
echo PROMPT before activation: %PROMPT%
where python
python --version
python -c "import sys,platform;print('version:',sys.version);print('executable:',sys.executable);print('prefix:',sys.prefix);print('platform:',platform.platform())"
where py
py --version
py list
py -3.13 --version
where pip
pip --version

echo.
echo =====================================================================
echo BLOCK 2 - lecture 04: venv create, activate in Command Prompt, deactivate
echo =====================================================================
cd /d "%NEUTRAL%"
setlocal disabledelayedexpansion
echo import sys> check_env.py
echo print(sys.version.split()[0])>> check_env.py
echo print(sys.prefix != sys.base_prefix)>> check_env.py
endlocal
echo ---- check_env.py content:
type check_env.py
echo ---- before activation:
python check_env.py
python -m venv .venv
echo venv create exit code: %ERRORLEVEL%
if exist .venv\Scripts\python.exe (echo OK .venv\Scripts\python.exe exists) else (echo MISSING .venv\Scripts\python.exe)
if exist .venv\Scripts\activate.bat (echo OK .venv\Scripts\activate.bat exists) else (echo MISSING .venv\Scripts\activate.bat)
echo PROMPT before activation: %PROMPT%
call .venv\Scripts\activate.bat
echo activation exit code: %ERRORLEVEL%
echo PROMPT after activation: %PROMPT%
echo VIRTUAL_ENV=%VIRTUAL_ENV%
where python
python -V
python -c "import sys;print('executable:',sys.executable);print('prefix:',sys.prefix);print('base_prefix:',sys.base_prefix)"
pip --version
echo ---- inside the venv:
python check_env.py
call .venv\Scripts\deactivate.bat
echo PROMPT after deactivate: %PROMPT%
echo VIRTUAL_ENV after deactivate=%VIRTUAL_ENV%
where python
echo ---- back outside the venv:
python check_env.py

echo.
echo ---- PATH isolation test in a child scope, Server behaviour
setlocal
set "PATH=C:\Windows\System32"
echo PATH restricted to C:\Windows\System32
where python
python --version
endlocal
echo PATH restored for the rest of the run.

echo.
echo =====================================================================
echo BLOCK 3 - lecture 05: report.py stages in cut order
echo =====================================================================
cd /d "%NEUTRAL%"
echo print("DAILY SHIPMENT REPORT")> c006_report.py
echo print("DAILY SHIPMENT REPORT")> c010_report.py
echo print("shipment: SH-2214")>> c010_report.py
echo print("status: delivered")>> c010_report.py
echo print("DAILY SHIPMENT REPORT")> c012_report_swapped.py
echo print("status: delivered")>> c012_report_swapped.py
echo print("shipment: SH-2214")>> c012_report_swapped.py
echo print("DAILY SHIPMENT REPORT")> c020_report.py
echo print("shipment: SH-2214")>> c020_report.py
echo print("orders: 12")>> c020_report.py
echo print("status: delivered")>> c020_report.py
echo print("DAILY SHIPMENT REPORT")> c024_report.py
rem The unbalanced quote below breaks redirection parsing if it is written inline,
rem so it is expanded from a variable instead.
set "C024LINE=print("shipment: SH-2214)"
echo !C024LINE!>> c024_report.py
echo print("orders: 12")>> c024_report.py
echo print("DAILY SHIPMENT REPORT")> c027_report.py
echo  print("shipment: SH-2214")>> c027_report.py
echo print("orders: 12")>> c027_report.py
echo print("DAILY SHIPMENT REPORT")> c030_report.py
echo print("shipment: SH-2214")>> c030_report.py
echo prnt("orders: 12")>> c030_report.py
echo print("status: delivered")>> c030_report.py
echo # daily_report.py> c036_daily_report.py
echo print("DAILY SHIPMENT REPORT")>> c036_daily_report.py
echo print("shipment: SH-2214")>> c036_daily_report.py
echo print("orders: 12")>> c036_daily_report.py
echo print("units: 34")>> c036_daily_report.py
echo print("updated: 07:00")>> c036_daily_report.py

echo.
echo ---- stage c006
copy /y c006_report.py report.py >nul
type report.py
python report.py
echo (exit %ERRORLEVEL%)
echo.
echo ---- stage c010
copy /y c010_report.py report.py >nul
type report.py
python report.py
echo (exit %ERRORLEVEL%)
echo.
echo ---- stage c012 swapped order
type c012_report_swapped.py
python c012_report_swapped.py
echo (exit %ERRORLEVEL%)
echo.
echo ---- stage c020
copy /y c020_report.py report.py >nul
type report.py
python report.py
echo (exit %ERRORLEVEL%)
echo.
echo ---- stage c024 syntax error
copy /y c024_report.py report.py >nul
type report.py
python report.py
echo (exit %ERRORLEVEL%)
echo.
echo ---- stage c027 indentation error
copy /y c027_report.py report.py >nul
type report.py
python report.py
echo (exit %ERRORLEVEL%)
echo.
echo ---- stage c030 name error
copy /y c030_report.py report.py >nul
type report.py
python report.py
echo (exit %ERRORLEVEL%)
echo.
echo ---- restore the good version and run the absent file
copy /y c020_report.py report.py >nul
if exist reportt.py (echo PRECONDITION FAILED: reportt.py exists) else (echo OK reportt.py absent)
python reportt.py
echo (exit %ERRORLEVEL%)
python report.py
echo (exit %ERRORLEVEL%)
echo.
echo ---- daily_report.py, two consecutive runs
copy /y c036_daily_report.py daily_report.py >nul
type daily_report.py
python daily_report.py
echo (exit %ERRORLEVEL%)
python daily_report.py
echo (exit %ERRORLEVEL%)

echo.
echo =====================================================================
echo BLOCK 3b - lecture 05 REPL through ConPTY
echo =====================================================================
set "PYTHON_BASIC_REPL=1"
echo PYTHON_BASIC_REPL=%PYTHON_BASIC_REPL%
python -m pip install --disable-pip-version-check pywinpty
if not exist "%NEUTRAL%" mkdir "%NEUTRAL%"
echo neutral working directory: %NEUTRAL%
cd /d "%NEUTRAL%"
cd
dir /b "%NEUTRAL%"
python "%REPO%\conpty-capture.py" --script "%REPO%\lecture05-repl.txt" --workdir "%NEUTRAL%" --out "%ROOT%\05\repl-transcript.txt"
echo ---- repl transcript, control sequences removed for reading:
type "%ROOT%\05\repl-transcript.clean.txt"
echo ---- raw transcript is in the job workspace at %ROOT%\05\repl-transcript.txt

echo.
echo =====================================================================
echo BLOCK 4 - integrity
echo =====================================================================
certutil -hashfile "%NEUTRAL%\report.py" SHA256
echo done
exit /b 0
