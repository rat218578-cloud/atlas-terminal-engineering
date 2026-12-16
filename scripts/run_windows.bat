@echo off
setlocal
cd /d "%~dp0.."
if not exist .venv\Scripts\python.exe python -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -e .
if not exist data mkdir data
set TERMINAL_DB_PATH=%CD%\data\terminal.db
echo Starting ATLAS Independent Financial Workstation...
echo Open http://127.0.0.1:8000
python -m uvicorn app.main:app --app-dir services\api --host 127.0.0.1 --port 8000
