@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if exist ".venv\Scripts\python.exe" (
 ".venv\Scripts\python.exe" launch.py %*
) else (
 where py >nul 2>nul
 if errorlevel 1 (python launch.py %*) else (py -3 launch.py %*)
)
set "rc=%errorlevel%"
if not "%rc%"=="0" pause
exit /b %rc%
