@echo off
rem -------------------------------------------------
rem  PMS Front‑end starter script
rem -------------------------------------------------

rem Change to the frontend folder (relative to this script)
pushd "%~dp0frontend"

if not exist package.json (
    echo "package.json not found. Please run this script from the project root."
    popd
    exit /b 1
)

rem Install dependencies (only the first time)
if not exist node_modules (
    echo Installing npm dependencies ...
    npm install
) else (
    echo Dependencies already installed.
)

rem Start the dev server
echo Starting Vite development server ...
npm run dev

popd
