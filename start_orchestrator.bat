@echo off
REM Gold Tier Orchestrator - Start Script
REM Starts all watchers and schedulers for the AI Employee Vault

echo ========================================
echo   AI Employee Vault - Gold Tier
echo   Starting Orchestrator...
echo ========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.8+
    pause
    exit /b 1
)

REM Check if dependencies are installed
python -c "import schedule, watchdog" >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ERROR: Failed to install dependencies
        pause
        exit /b 1
    )
)

REM Start orchestrator
echo Starting orchestrator...
echo Press Ctrl+C to stop
echo.
python orchestrator.py

pause
