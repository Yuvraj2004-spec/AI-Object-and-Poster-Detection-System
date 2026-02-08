@echo off
title AI Detection Backend Server
cd /d "%~dp0"
echo ========================================
echo   AI DETECTION BACKEND SERVER
echo   Training Data: CarDekho.com + Amazon.in
echo ========================================
echo.
echo Starting server on http://localhost:8000
echo.
python src/main.py
pause
