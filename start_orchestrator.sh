#!/bin/bash
# Gold Tier Orchestrator - Start Script (Linux/Mac)
# Starts all watchers and schedulers for the AI Employee Vault

echo "========================================"
echo "  AI Employee Vault - Gold Tier"
echo "  Starting Orchestrator..."
echo "========================================"
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 not found. Please install Python 3.8+"
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "Python version: $PYTHON_VERSION"

# Check if dependencies are installed
python3 -c "import schedule, watchdog" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Installing dependencies..."
    pip3 install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "ERROR: Failed to install dependencies"
        exit 1
    fi
fi

# Start orchestrator
echo "Starting orchestrator..."
echo "Press Ctrl+C to stop"
echo ""
python3 orchestrator.py
