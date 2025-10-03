@echo off
REM Docker CI/CD Demo Deployment Script for Windows
REM This script provides easy deployment options for different environments

setlocal enabledelayedexpansion

REM Default values
set ENVIRONMENT=development
set COMPOSE_FILE=docker-compose.yml

REM Function to show usage
if "%1"=="" goto show_usage
if "%1"=="-h" goto show_usage
if "%1"=="--help" goto show_usage

REM Check prerequisites
call :check_prerequisites
if errorlevel 1 exit /b 1

REM Parse command
if "%1"=="start" goto start_app
if "%1"=="build" goto build_images
if "%1"=="test" goto run_tests
if "%1"=="stop" goto stop_services
if "%1"=="clean" goto cleanup
if "%1"=="logs" goto show_logs
if "%1"=="health" goto check_health

echo [ERROR] Unknown command: %1
goto show_usage

:show_usage
echo Usage: %0 COMMAND
echo.
echo Commands:
echo   start       Start production environment
echo   build       Build Docker images
echo   test        Run tests
echo   stop        Stop all services
echo   clean       Clean up containers and images
echo   logs        Show application logs
echo   health      Check application health
echo.
echo Examples:
echo   %0 start       # Start production environment
echo   %0 test        # Run all tests
exit /b 0

:check_prerequisites
echo [INFO] Checking prerequisites...

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not installed. Please install Docker first.
    exit /b 1
)

REM Check if Docker Compose is installed
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker Compose is not installed. Please install Docker Compose first.
    exit /b 1
)

REM Check if Docker daemon is running
docker info >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker daemon is not running. Please start Docker first.
    exit /b 1
)

echo [SUCCESS] All prerequisites are met
exit /b 0

:start_app
echo [INFO] Starting production environment...
set ENVIRONMENT=production
docker-compose -f docker-compose.yml up -d --build
if errorlevel 1 (
    echo [ERROR] Failed to start production environment
    exit /b 1
)
echo [SUCCESS] Production environment started
echo [INFO] Application available at: http://localhost:5000
exit /b 0

:build_images
echo [INFO] Building Docker images...
set BUILD_DATE=%date% %time%
set VERSION=1.0.0
docker-compose -f docker-compose.yml build
if errorlevel 1 (
    echo [ERROR] Failed to build images
    exit /b 1
)
echo [SUCCESS] Images built successfully
exit /b 0

:run_tests
echo [INFO] Running tests...
docker build -t docker-cicd-demo:test .
docker run --rm docker-cicd-demo:test python -m pytest test_app.py -v
if errorlevel 1 (
    echo [ERROR] Tests failed
    exit /b 1
)
echo [SUCCESS] Tests completed
exit /b 0

:stop_services
echo [INFO] Stopping services...
docker-compose -f docker-compose.yml down
echo [SUCCESS] Services stopped
exit /b 0

:cleanup
echo [INFO] Cleaning up containers and images...
docker-compose -f docker-compose.yml down --remove-orphans
docker image prune -f
docker volume prune -f
echo [SUCCESS] Cleanup completed
exit /b 0

:show_logs
echo [INFO] Showing application logs...
docker-compose -f docker-compose.yml logs -f app
exit /b 0

:check_health
echo [INFO] Checking application health...
timeout /t 5 /nobreak >nul
curl -f http://localhost:5000/health
if errorlevel 1 (
    echo [ERROR] Application health check failed
    exit /b 1
)
echo [SUCCESS] Application is healthy
exit /b 0
