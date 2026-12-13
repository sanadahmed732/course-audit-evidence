@echo off
rem =====================================================================
rem  Block zero - environment capture for the nine-lecture Windows batch.
rem  Nothing is installed, nothing is pinned, no lecture command is run.
rem  This records the runner exactly as it comes.
rem =====================================================================
setlocal enableextensions
chcp 65001 >nul

echo ==== block zero ====
echo.
echo ---- ver
ver
echo.
echo ---- where python
where python
echo (exit %ERRORLEVEL%)
echo.
echo ---- python --version
python --version
echo (exit %ERRORLEVEL%)
echo.
echo ---- py --version
py --version
echo (exit %ERRORLEVEL%)
echo.
echo ---- where sqlite3
where sqlite3
echo (exit %ERRORLEVEL%)
echo.
echo ---- sqlite3 --version
sqlite3 --version
echo (exit %ERRORLEVEL%)
echo.
echo ---- set PATH
set PATH
echo.
echo ---- ComSpec
echo %ComSpec%
echo ==== end block zero ====
exit /b 0
