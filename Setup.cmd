@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
 where py >nul 2>nul
 if errorlevel 1 (python -m venv .venv) else (py -3 -m venv .venv)
)
if errorlevel 1 goto failed
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto failed
echo Create the initial administrator account.
.venv\Scripts\python.exe server.py admin
if errorlevel 1 goto failed
echo Ready. Use Start server if launching separately.
exit /b 0
:failed
echo Setup did not complete. Check Python, package access and account creation.
pause
exit /b 1
