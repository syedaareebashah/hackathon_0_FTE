#!/bin/bash
# WhatsApp Automation Startup Script for Linux/Mac
# Starts both the watcher and automation loop in separate terminals

echo "========================================"
echo "WhatsApp Automation System"
echo "========================================"
echo ""
echo "Starting components..."
echo ""

# Detect terminal emulator
if command -v gnome-terminal &> /dev/null; then
    TERMINAL="gnome-terminal --"
elif command -v xterm &> /dev/null; then
    TERMINAL="xterm -e"
elif command -v konsole &> /dev/null; then
    TERMINAL="konsole -e"
else
    echo "Error: No terminal emulator found"
    echo "Please install gnome-terminal, xterm, or konsole"
    exit 1
fi

# Start WhatsApp Watcher
echo "[1/2] Starting WhatsApp Watcher..."
$TERMINAL python3 whatsapp_watcher.py &
sleep 2

# Start Automation Loop
echo "[2/2] Starting Automation Loop..."
$TERMINAL python3 whatsapp_automation_loop.py &
sleep 2

echo ""
echo "========================================"
echo "Both components started!"
echo "========================================"
echo ""
echo "Two new terminals opened:"
echo "  1. WhatsApp Watcher - Detects incoming messages"
echo "  2. WhatsApp Automation - Processes and sends replies"
echo ""
echo "To stop: Close both terminals or press Ctrl+C in each"
echo ""
echo "Logs location: Logs/"
echo ""
