@echo off
echo ===============================================
echo 🚀 AI Detection System Launcher
echo ===============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    py --version >nul 2>&1
    if errorlevel 1 (
        echo ❌ ERROR: Python is not installed
        echo.
        echo 📥 SOLUTION: Install Python first - see INSTALL_PYTHON_FIRST.md
        pause
        exit /b 1
    ) else (
        echo ✅ Python found via py launcher
        set PYTHON_CMD=py
    )
) else (
    echo ✅ Python found in PATH
    set PYTHON_CMD=python
)

echo Python found! Version:
%PYTHON_CMD% --version
echo.

REM Check if requirements are installed
%PYTHON_CMD% -m pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies...
    %PYTHON_CMD% -m pip install -r requirements.txt
    if errorlevel 1 (
        echo ERROR: Failed to install dependencies
        pause
        exit /b 1
    )
)

REM Check if models exist
if not exist "models\yolov8n.pt" (
    echo Downloading AI models...
    %PYTHON_CMD% scripts\download_models.py
    if errorlevel 1 (
        echo ERROR: Failed to download models
        pause
        exit /b 1
    )
)

echo.
echo ====================================
echo Starting AI Detection System...
echo ====================================
echo.
echo Web Interface will be available at:
echo http://localhost:8000
echo.
echo Press Ctrl+C to stop the server
echo.

REM Start the application
%PYTHON_CMD% src\main.py

pause