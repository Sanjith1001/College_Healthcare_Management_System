@echo off
echo ==========================================
echo Institute Medical Emergency Management
echo Quick Start Script
echo ==========================================
echo.

REM Check if Docker is running
docker info >nul 2>&1
if errorlevel 1 (
    echo X Docker is not running. Please start Docker Desktop first.
    pause
    exit /b 1
)

echo [OK] Docker is running
echo.

REM Stop any existing containers
echo [STOP] Stopping existing containers...
docker-compose down

echo.
echo [START] Starting services...
echo This may take a few minutes on first run...
echo.

REM Build and start containers
docker-compose up --build -d

echo.
echo [WAIT] Waiting for services to be ready...
timeout /t 10 /nobreak >nul

echo.
echo ==========================================
echo [OK] Application is ready!
echo ==========================================
echo.
echo Frontend: http://localhost:3000
echo Backend API: http://localhost:5000
echo MySQL: localhost:3306
echo.
echo Demo Credentials:
echo    Admin: admin / admin123
echo    Staff: staff1 / staff123
echo    Hostel Rep: rep1 / rep123
echo.
echo View logs: docker-compose logs -f
echo Stop services: docker-compose down
echo.
pause
