@echo off
REM Production Deployment Script for Windows
REM Run as Administrator

echo ========================================
echo AI Detection System - Windows Deployment
echo ========================================
echo.

REM Check if Docker Desktop is running
docker version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not running. Please start Docker Desktop.
    pause
    exit /b 1
)
echo [OK] Docker is running

REM Check if docker-compose is available
docker-compose version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker Compose not found.
    pause
    exit /b 1
)
echo [OK] Docker Compose found

echo.
echo Step 1: Creating environment file...
if not exist .env (
    (
        echo # Backend Configuration
        echo DEBUG=false
        echo HOST=0.0.0.0
        echo PORT=8000
        echo.
        echo # Frontend Configuration
        echo VITE_API_URL=http://localhost:8000
    ) > .env
    echo [OK] .env file created
) else (
    echo [OK] .env file already exists
)

echo.
echo Step 2: Building Docker images...
docker-compose build
if errorlevel 1 (
    echo [ERROR] Build failed
    pause
    exit /b 1
)
echo [OK] Images built successfully

echo.
echo Step 3: Starting services...
docker-compose up -d
if errorlevel 1 (
    echo [ERROR] Failed to start services
    pause
    exit /b 1
)
echo [OK] Services started

echo.
echo Step 4: Waiting for services to be ready...
timeout /t 10 /nobreak >nul

echo.
echo ========================================
echo Deployment Complete!
echo ========================================
echo.
echo Access your application:
echo   Frontend: http://localhost:8080
echo   Backend:  http://localhost:8000
echo   API Docs: http://localhost:8000/docs
echo.
echo Useful commands:
echo   View logs:     docker-compose logs -f
echo   Stop services: docker-compose down
echo   Restart:       docker-compose restart
echo   Status:        docker-compose ps
echo.
pause
