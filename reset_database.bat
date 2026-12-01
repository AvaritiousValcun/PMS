@echo off
rem Wipes the SQLite database and recreates it with the seeded starter data.
pushd "%~dp0backend"
if exist instance\pms.db del instance\pms.db
if exist pms.db del pms.db
call .venv\Scripts\activate
python -m flask --app run.py db upgrade
python -m flask --app run.py seed
popd
echo Database reset.
