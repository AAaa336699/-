@echo off
rem BZT Browser - normal start (no console window)
setlocal
cd /d "%~dp0"
set "PYW=C:\Users\Admin\AppData\Local\Programs\Python\Python315\pythonw.exe"
if exist "%PYW%" goto launch
set "PYW=pythonw"
:launch
start "" "%PYW%" "%~dp0browser.py"
exit
