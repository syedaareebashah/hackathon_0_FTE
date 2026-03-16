#!/usr/bin/env python3
"""
Gold Tier System Status Checker
Verifies all components are properly configured and running.
"""

import os
import sys
from pathlib import Path
import subprocess
import json

VAULT_ROOT = Path(__file__).parent

# Color codes for terminal output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'


def print_status(message, status):
    """Print status message with color"""
    if status == "OK":
        print(f"{GREEN}[OK]{RESET} {message}")
        return True
    elif status == "WARN":
        print(f"{YELLOW}[WARN]{RESET} {message}")
        return True
    else:
        print(f"{RED}[FAIL]{RESET} {message}")
        return False


def check_python_version():
    """Check Python version"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        return print_status(f"Python {version.major}.{version.minor}.{version.micro}", "OK")
    else:
        return print_status(f"Python {version.major}.{version.minor}.{version.micro} (requires 3.8+)", "FAIL")


def check_dependencies():
    """Check if required Python packages are installed"""
    required = ['schedule', 'watchdog', 'google.auth', 'playwright', 'requests']
    missing = []

    for package in required:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)

    if not missing:
        return print_status(f"All dependencies installed", "OK")
    else:
        return print_status(f"Missing dependencies: {', '.join(missing)}", "FAIL")


def check_folder_structure():
    """Check if required folders exist"""
    required_folders = [
        'Inbox', 'Needs_Action', 'Plans', 'Pending_Approval',
        'Approved', 'Rejected', 'Done', 'Logs', 'Temp', 'Briefings'
    ]

    missing = []
    for folder in required_folders:
        folder_path = VAULT_ROOT / folder
        if not folder_path.exists():
            missing.append(folder)
            folder_path.mkdir(exist_ok=True)

    if not missing:
        return print_status("Folder structure complete", "OK")
    else:
        return print_status(f"Created missing folders: {', '.join(missing)}", "WARN")


def check_watcher_scripts():
    """Check if watcher scripts exist"""
    watchers = ['gmail_watcher.py', 'whatsapp_watcher.py', 'filesystem_watcher.py']
    missing = []

    for watcher in watchers:
        if not (VAULT_ROOT / watcher).exists():
            missing.append(watcher)

    if not missing:
        return print_status("All watcher scripts present", "OK")
    else:
        return print_status(f"Missing watchers: {', '.join(missing)}", "FAIL")


def check_orchestrator():
    """Check if orchestrator exists"""
    if (VAULT_ROOT / "orchestrator.py").exists():
        return print_status("Orchestrator script present", "OK")
    else:
        return print_status("Orchestrator script missing", "FAIL")


def check_ralph_loop():
    """Check if Ralph Wiggum loop exists"""
    if (VAULT_ROOT / "ralph_loop.py").exists():
        return print_status("Ralph Wiggum loop present", "OK")
    else:
        return print_status("Ralph Wiggum loop missing", "FAIL")


def check_gmail_credentials():
    """Check if Gmail credentials exist"""
    token_path = VAULT_ROOT / "secure" / "gmail_token.json"
    creds_path = VAULT_ROOT / "secure" / "credentials.json"

    if token_path.exists():
        return print_status("Gmail token found (authenticated)", "OK")
    elif creds_path.exists():
        return print_status("Gmail credentials found (needs authentication)", "WARN")
    else:
        return print_status("Gmail credentials missing", "FAIL")


def check_whatsapp_session():
    """Check if WhatsApp session exists"""
    session_path = VAULT_ROOT / "secure" / "whatsapp_session"

    if session_path.exists() and any(session_path.iterdir()):
        return print_status("WhatsApp session found", "OK")
    else:
        return print_status("WhatsApp session missing (needs QR scan)", "WARN")


def check_mcp_config():
    """Check if MCP servers are configured"""
    config_path = VAULT_ROOT / ".claude.json"

    if not config_path.exists():
        return print_status("MCP config missing (.claude.json)", "FAIL")

    try:
        with open(config_path, 'r') as f:
            config = json.load(f)

        servers = config.get('mcpServers', {})
        if servers:
            server_names = ', '.join(servers.keys())
            return print_status(f"MCP servers configured: {server_names}", "OK")
        else:
            return print_status("No MCP servers configured", "WARN")
    except Exception as e:
        return print_status(f"MCP config error: {e}", "FAIL")


def check_running_processes():
    """Check if orchestrator or watchers are running"""
    try:
        if sys.platform == "win32":
            result = subprocess.run(
                ['tasklist', '/FI', 'IMAGENAME eq python.exe'],
                capture_output=True,
                text=True
            )
            output = result.stdout
        else:
            result = subprocess.run(
                ['ps', 'aux'],
                capture_output=True,
                text=True
            )
            output = result.stdout

        running = []
        if 'orchestrator.py' in output:
            running.append('orchestrator')
        if 'gmail_watcher.py' in output:
            running.append('gmail_watcher')
        if 'whatsapp_watcher.py' in output:
            running.append('whatsapp_watcher')
        if 'filesystem_watcher.py' in output:
            running.append('filesystem_watcher')

        if running:
            return print_status(f"Running processes: {', '.join(running)}", "OK")
        else:
            return print_status("No processes running (use start_orchestrator to start)", "WARN")
    except Exception as e:
        return print_status(f"Could not check processes: {e}", "WARN")


def check_dashboard():
    """Check if Dashboard exists"""
    if (VAULT_ROOT / "Dashboard.md").exists():
        return print_status("Dashboard.md present", "OK")
    else:
        return print_status("Dashboard.md missing", "FAIL")


def check_documentation():
    """Check if key documentation exists"""
    docs = ['README_gold.md', 'QUICKSTART_GOLD.md', 'Company_Handbook.md']
    missing = []

    for doc in docs:
        if not (VAULT_ROOT / doc).exists():
            missing.append(doc)

    if not missing:
        return print_status("Documentation complete", "OK")
    else:
        return print_status(f"Missing docs: {', '.join(missing)}", "WARN")


def main():
    """Run all checks"""
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}  AI Employee Vault - Gold Tier Status Check{RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")

    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Folder Structure", check_folder_structure),
        ("Watcher Scripts", check_watcher_scripts),
        ("Orchestrator", check_orchestrator),
        ("Ralph Wiggum Loop", check_ralph_loop),
        ("Gmail Credentials", check_gmail_credentials),
        ("WhatsApp Session", check_whatsapp_session),
        ("MCP Configuration", check_mcp_config),
        ("Running Processes", check_running_processes),
        ("Dashboard", check_dashboard),
        ("Documentation", check_documentation),
    ]

    results = []
    for name, check_func in checks:
        print(f"\n{name}:")
        results.append(check_func())

    # Summary
    passed = sum(results)
    total = len(results)

    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"\n{BLUE}Summary:{RESET} {passed}/{total} checks passed\n")

    if passed == total:
        print(f"{GREEN}[SUCCESS] System is ready!{RESET}")
        print(f"\nTo start the orchestrator:")
        print(f"  Windows: start_orchestrator.bat")
        print(f"  Linux/Mac: ./start_orchestrator.sh")
    elif passed >= total * 0.7:
        print(f"{YELLOW}[WARNING] System is mostly ready, but some components need attention.{RESET}")
        print(f"\nReview the warnings above and fix any issues.")
    else:
        print(f"{RED}[ERROR] System is not ready. Please fix the errors above.{RESET}")
        print(f"\nSee QUICKSTART_GOLD.md for setup instructions.")

    print(f"\n{BLUE}{'='*60}{RESET}\n")

    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
