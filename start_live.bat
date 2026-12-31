@echo off
cd /d "%~dp0"
set "PY=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" -m pip install -r requirements-live.txt
if errorlevel 1 pause & exit /b 1
"%PY%" live_teacher.py
pause
