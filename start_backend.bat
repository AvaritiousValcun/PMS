@echo off
rem Starts the API on http://localhost:5000 (creates the database on first run)
pushd "%~dp0backend"
if not exist .venv ( python -m venv .venv )
call .venv\Scripts\activate
python -m pip install -q -r requirements-dev.txt
if not exist .env copy ..\.env.example .env >nul
python -m flask --app run.py db upgrade
python -m flask --app run.py seed
python run.py
popd
