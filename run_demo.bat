@echo off
setlocal
cd /d "%~dp0"

echo Starting Meeting Productivity Analyzer...
echo.
echo The browser will open at http://127.0.0.1:8765/
echo Press Ctrl+C in this window to stop the server.
echo.

start "" powershell -NoProfile -ExecutionPolicy Bypass -Command "Start-Sleep -Seconds 2; Start-Process 'http://127.0.0.1:8765/'"
python meeting_server.py

echo.
pause
