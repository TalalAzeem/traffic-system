@echo off
setlocal

cd /d "%~dp0"
set "PYTHON=python"

if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -c "import flask" >nul 2>&1
    if not errorlevel 1 set "PYTHON=.venv\Scripts\python.exe"
)

echo Starting AI Traffic Management frontend and backend...

curl.exe --silent --fail http://127.0.0.1:5000/health >nul 2>&1
if not errorlevel 1 (
    echo The server is already running at http://127.0.0.1:5000/
    start "" "http://127.0.0.1:5000/"
    exit /b 0
)

start "AI Traffic Management Server" /b "%PYTHON%" app.py

set "READY="
for /L %%I in (1,1,30) do (
    curl.exe --silent --fail http://127.0.0.1:5000/health >nul 2>&1
    if not errorlevel 1 (
        set "READY=1"
        goto server_ready
    )
    timeout /t 1 /nobreak >nul
)

echo The server did not start within 30 seconds.
echo Check the server window for the error details.
exit /b 1

:server_ready
start "" "http://127.0.0.1:5000/"

endlocal
