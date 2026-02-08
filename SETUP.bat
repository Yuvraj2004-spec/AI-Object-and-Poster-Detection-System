@echo off
echo.
echo ========================================
echo   OBJECTVERSE - Quick Setup Script
echo ========================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found!
    echo Please install Python 3.8+ from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo [OK] Python found
python --version

:: Check Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js not found!
    echo Please install Node.js 18+ from https://nodejs.org/
    pause
    exit /b 1
)

echo [OK] Node.js found
node --version

echo.
echo ========================================
echo   Step 1: Backend Setup
echo ========================================
echo.

:: Install backend dependencies
echo Installing backend dependencies...
pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install backend dependencies
    pause
    exit /b 1
)

echo [OK] Backend dependencies installed

:: Download models
echo.
echo Downloading AI models...
python scripts\download_models.py
if errorlevel 1 (
    echo [ERROR] Failed to download models
    pause
    exit /b 1
)

echo [OK] Models downloaded

echo.
echo ========================================
echo   Step 2: Frontend Setup
echo ========================================
echo.

:: Install frontend dependencies
cd futuristic-ui
echo Installing frontend dependencies (this may take a few minutes)...
call npm install
if errorlevel 1 (
    echo [ERROR] Failed to install frontend dependencies
    echo Trying with --legacy-peer-deps...
    call npm install --legacy-peer-deps
    if errorlevel 1 (
        echo [ERROR] Frontend installation failed
        cd ..
        pause
        exit /b 1
    )
)

echo [OK] Frontend dependencies installed
cd ..

echo.
echo ========================================
echo   Setup Complete!
echo ========================================
echo.
echo To start the system:
echo.
echo   1. Backend (Terminal 1):
echo      python AI_Detection_System\src\main.py
echo.
echo   2. Frontend (Terminal 2):
echo      cd futuristic-ui
echo      npm run dev
echo.
echo   3. Open browser:
echo      http://localhost:3000
echo.
echo Press any key to start the backend server now...
pause >nul

echo.
echo Starting backend server...
python AI_Detection_System\src\main.py
