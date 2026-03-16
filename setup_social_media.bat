@echo off
REM Quick Start Script for Social Media Integration
REM Run this to set up everything automatically

echo ========================================
echo   Social Media Integration Setup
echo ========================================
echo.

REM Check Node.js
echo [1/5] Checking Node.js...
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js not found. Please install from https://nodejs.org/
    pause
    exit /b 1
)
echo Node.js found!

REM Install Facebook/Instagram MCP dependencies
echo.
echo [2/5] Installing Facebook/Instagram MCP dependencies...
cd mcp\browser-fb-ig
call npm install
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
cd ..\..

REM Install Twitter/X MCP dependencies
echo.
echo [3/5] Installing Twitter/X MCP dependencies...
cd mcp\browser-twitter
call npm install
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
cd ..\..

REM Install Playwright browsers
echo.
echo [4/5] Installing Playwright browsers (this may take a few minutes)...
cd mcp\browser-fb-ig
call npx playwright install chromium
cd ..\..

REM Register MCP servers
echo.
echo [5/5] Registering MCP servers...
echo.
echo Run these commands manually:
echo   claude mcp add browser-fb-ig -- node ./mcp/browser-fb-ig/index.js
echo   claude mcp add browser-twitter -- node ./mcp/browser-twitter/index.js
echo.

echo ========================================
echo   Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Register MCP servers (see commands above)
echo 2. Generate a test post: claude "Use post-facebook skill"
echo 3. Check HOW_TO_RUN_SOCIAL_MEDIA.md for details
echo.

pause
