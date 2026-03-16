@echo off
REM Gold Tier Orchestrator - Stop Script
REM Stops all running watchers and orchestrator processes

echo ========================================
echo   AI Employee Vault - Gold Tier
echo   Stopping Orchestrator...
echo ========================================
echo.

REM Kill orchestrator process
echo Stopping orchestrator...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq orchestrator.py*" >nul 2>&1

REM Kill watcher processes
echo Stopping watchers...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq gmail_watcher.py*" >nul 2>&1
taskkill /F /IM python.exe /FI "WINDOWTITLE eq whatsapp_watcher.py*" >nul 2>&1
taskkill /F /IM python.exe /FI "WINDOWTITLE eq filesystem_watcher.py*" >nul 2>&1

echo.
echo All processes stopped.
echo.

pause
