@echo off
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (python tutor.py %*) else (py -3 tutor.py %*)
pause
