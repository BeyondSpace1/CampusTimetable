@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if not exist ".venv\Scripts\python.exe" goto setup
if not exist "campus.db" goto setup
".venv\Scripts\python.exe" -c "import sqlite3, flask, waitress, pyotp, argon2, qrcode, sys; sys.exit(0 if sqlite3.connect('campus.db').execute('SELECT 1 FROM users WHERE active=1 AND secret IS NOT NULL').fetchone() else 1)"
if not errorlevel 1 goto launch
:setup
call Setup.cmd
if errorlevel 1 exit /b 1
:launch
call Start.cmd
