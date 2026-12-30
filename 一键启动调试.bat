@echo off
rem BZT Browser - debug start (keeps console, shows errors)
setlocal
cd /d "%~dp0"
set "PY=C:\Users\Admin\AppData\Local\Programs\Python\Python315\python.exe"
if exist "%PY%" goto launch
set "PY=python"
:launch
"%PY%" "%~dp0browser.py"
echo.
echo ========================================
echo exit code: %ERRORLEVEL%
echo ========================================
pause
