@echo off
title Backend Server - DO NOT CLOSE
color 0A
cd /d "%~dp0"
:loop
echo ========================================
echo   AI DETECTION BACKEND
echo   Press Ctrl+C to stop
echo ========================================
python src/main.py
echo.
echo Server stopped. Restarting in 3 seconds...
timeout /t 3 /nobreak
goto loop
