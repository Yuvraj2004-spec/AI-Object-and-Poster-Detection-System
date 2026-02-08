@echo off
echo ===============================================
echo 🐍 Python Auto-Installer for AI Detection System
echo ===============================================
echo.

echo 📋 Checking if Python is already installed...
python --version >nul 2>&1
if not errorlevel 1 (
    echo ✅ Python is already installed!
    python --version
    echo.
    echo 🚀 Ready to launch AI Detection System!
    echo Double-click LAUNCH.bat to start
    pause
    exit /b 0
)

echo ❌ Python not found. Let's install it automatically!
echo.

echo 📥 Downloading Python installer...
echo This may take a few minutes depending on your internet speed...
echo.

REM Download Python installer using PowerShell
powershell -Command "& {Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.12.6/python-3.12.6-amd64.exe' -OutFile 'python-installer.exe'}"

if not exist "python-installer.exe" (
    echo ❌ Download failed. Please install manually:
    echo 1. Go to: https://www.python.org/downloads/
    echo 2. Download Python 3.12+
    echo 3. Run installer and check "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

echo ✅ Download complete!
echo.
echo 🔧 Installing Python with correct settings...
echo ⚠️  This will install Python with PATH automatically configured
echo.

REM Install Python silently with PATH
python-installer.exe /quiet InstallAllUsers=1 PrependPath=1 Include_test=0

echo.
echo ⏳ Waiting for installation to complete...
timeout /t 30 /nobreak >nul

echo.
echo 🧹 Cleaning up installer file...
del python-installer.exe >nul 2>&1

echo.
echo ✅ Installation complete! Verifying...
echo.

REM Refresh environment variables
call refreshenv >nul 2>&1

REM Test Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Python installed but may need computer restart
    echo.
    echo Please:
    echo 1. Restart your computer
    echo 2. Run LAUNCH.bat again
    echo.
) else (
    echo ✅ Python successfully installed!
    python --version
    echo.
    echo 🚀 Ready to launch your AI Detection System!
    echo Double-click LAUNCH.bat to start
)

echo.
pause