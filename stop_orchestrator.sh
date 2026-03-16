#!/bin/bash
# Gold Tier Orchestrator - Stop Script (Linux/Mac)
# Stops all running watchers and orchestrator processes

echo "========================================"
echo "  AI Employee Vault - Gold Tier"
echo "  Stopping Orchestrator..."
echo "========================================"
echo ""

# Kill orchestrator process
echo "Stopping orchestrator..."
pkill -f "python.*orchestrator.py" 2>/dev/null

# Kill watcher processes
echo "Stopping watchers..."
pkill -f "python.*gmail_watcher.py" 2>/dev/null
pkill -f "python.*whatsapp_watcher.py" 2>/dev/null
pkill -f "python.*filesystem_watcher.py" 2>/dev/null

echo ""
echo "All processes stopped."
echo ""
