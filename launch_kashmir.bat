@echo off
cd /d "%~dp0"
title KASHMIR - Global Islamic Knowledge Hub
if not exist .venv\Scripts\python.exe goto missing
chcp 65001 >nul
set PYTHONUTF8=1
echo ==========================================
echo KASHMIR - Global Islamic Knowledge Hub
echo Knowledge is an Amanah.
echo ==========================================
echo Local research mode
echo Open http://127.0.0.1:8000
echo Press CTRL+C to stop the server
.venv\Scripts\python.exe -m uvicorn api.main:app --host 127.0.0.1 --port 8000 --no-proxy-headers
goto end
:missing
echo Python virtual environment not found.
echo Prepare the local environment before launching.
:end
pause
