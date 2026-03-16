@echo off
REM WhatsApp Automation Startup Script for Windows
REM Starts both the watcher and automation loop in separate windows

echo ========================================
echo WhatsApp Automation System
echo ========================================
echo.
echo Starting components...
echo.

REM Start WhatsApp Watcher in new window
echo [1/2] Starting WhatsApp Watcher...
start "WhatsApp Watcher" cmd /k "python whatsapp_watcher.py"
timeout /t 2 /nobreak >nul

REM Start Automation Loop in new window
echo [2/2] Starting Automation Loop...
start "WhatsApp Automation" cmd /k "python whatsapp_automation_loop.py"
timeout /t 2 /nobreak >nul

echo.
echo ========================================
echo Both components started!
echo ========================================
echo.
echo Two new windows opened:
echo   1. WhatsApp Watcher - Detects incoming messages
echo   2. WhatsApp Automation - Processes and sends replies
echo.
echo To stop: Close both windows or press Ctrl+C in each
echo.
echo Logs location: Logs/
echo.
pause
