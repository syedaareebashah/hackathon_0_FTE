#!/usr/bin/env python3
"""
Gold Tier System Verification Script
Verifies all components are properly installed and configured.
"""

import os
import sys
import json
from pathlib import Path
import subprocess

# Colors for output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def print_header(text):
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}{text.center(60)}{RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")

def print_success(text):
    print(f"{GREEN}[OK]{RESET} {text}")

def print_error(text):
    print(f"{RED}[FAIL]{RESET} {text}")

def print_warning(text):
    print(f"{YELLOW}[WARN]{RESET} {text}")

def print_info(text):
    print(f"{BLUE}[INFO]{RESET} {text}")

# Get vault root
VAULT_ROOT = Path(__file__).parent

def check_python_version():
    """Check Python version is 3.12+"""
    version = sys.version_info
    if version.major == 3 and version.minor >= 12:
        print_success(f"Python version: {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print_error(f"Python version: {version.major}.{version.minor}.{version.micro} (requires 3.12+)")
        return False

def check_file_exists(filepath, description):
    """Check if a file exists"""
    if filepath.exists():
        print_success(f"{description}: {filepath.name}")
        return True
    else:
        print_error(f"{description}: {filepath.name} NOT FOUND")
        return False

def check_directory_exists(dirpath, description):
    """Check if a directory exists"""
    if dirpath.exists() and dirpath.is_dir():
        print_success(f"{description}: {dirpath.name}/")
        return True
    else:
        print_error(f"{description}: {dirpath.name}/ NOT FOUND")
        return False

def check_python_dependencies():
    """Check if required Python packages are installed"""
    required = [
        'watchdog',
        'schedule',
        'google-auth',
        'google-auth-oauthlib',
        'google-auth-httplib2',
        'google-api-python-client'
    ]

    missing = []
    for package in required:
        try:
            __import__(package.replace('-', '_'))
            print_success(f"Python package: {package}")
        except ImportError:
            print_error(f"Python package: {package} NOT INSTALLED")
            missing.append(package)

    return len(missing) == 0

def check_mcp_servers():
    """Check if MCP servers exist"""
    mcp_servers = [
        ('email', 'Email MCP'),
        ('browser-linkedin', 'LinkedIn MCP'),
        ('whatsapp-mcp', 'WhatsApp MCP'),
        ('browser-fb-ig', 'Facebook/Instagram MCP'),
        ('browser-twitter', 'Twitter/X MCP')
    ]

    all_exist = True
    for server_dir, description in mcp_servers:
        server_path = VAULT_ROOT / 'mcp' / server_dir
        if server_path.exists():
            print_success(f"{description}: mcp/{server_dir}/")
        else:
            print_error(f"{description}: mcp/{server_dir}/ NOT FOUND")
            all_exist = False

    return all_exist

def check_agent_skills():
    """Check if Agent Skills exist"""
    skills = [
        'process-needs-action',
        'triage-email',
        'process-whatsapp-message',
        'post-linkedin',
        'post-facebook',
        'post-instagram',
        'post-twitter',
        'generate-ceo-briefing',
        'generate-social-summary',
        'send-approved-email',
        'send-approved-whatsapp',
        'send-approved-linkedin-post',
        'send-approved-facebook-post',
        'send-approved-instagram-post',
        'send-approved-twitter-post'
    ]

    skills_dir = VAULT_ROOT / '.claude' / 'skills'
    all_exist = True

    for skill in skills:
        skill_path = skills_dir / skill / 'SKILL.md'
        if skill_path.exists():
            print_success(f"Skill: {skill}")
        else:
            print_warning(f"Skill: {skill} NOT FOUND (may be optional)")

    return True  # Don't fail on missing skills

def check_core_files():
    """Check if core system files exist"""
    core_files = [
        ('orchestrator.py', 'Orchestrator'),
        ('audit_log.py', 'Audit Logger'),
        ('ralph_loop.py', 'Ralph Wiggum Loop'),
        ('gmail_watcher.py', 'Gmail Watcher'),
        ('whatsapp_watcher.py', 'WhatsApp Watcher'),
        ('filesystem_watcher.py', 'Filesystem Watcher'),
        ('generate_briefing.py', 'CEO Briefing Generator'),
        ('check_status.py', 'Status Checker'),
        ('test_integration.py', 'Integration Tests')
    ]

    all_exist = True
    for filename, description in core_files:
        filepath = VAULT_ROOT / filename
        if not check_file_exists(filepath, description):
            all_exist = False

    return all_exist

def check_documentation():
    """Check if documentation files exist"""
    docs = [
        ('README.md', 'Main README'),
        ('ARCHITECTURE.md', 'Architecture Doc'),
        ('LESSONS_LEARNED.md', 'Lessons Learned'),
        ('DEMO_FLOW.md', 'Demo Flow'),
        ('SUBMISSION.md', 'Submission Guide'),
        ('GOLD_TIER_FINAL.md', 'Completion Summary'),
        ('QUICK_REFERENCE.md', 'Quick Reference')
    ]

    all_exist = True
    for filename, description in docs:
        filepath = VAULT_ROOT / filename
        if not check_file_exists(filepath, description):
            all_exist = False

    return all_exist

def check_directories():
    """Check if required directories exist"""
    dirs = [
        ('Needs_Action', 'Processing Queue'),
        ('Pending_Approval', 'Approval Queue'),
        ('Approved', 'Approved Items'),
        ('Done', 'Completed Archive'),
        ('Logs', 'Log Files'),
        ('Briefings', 'CEO Briefings'),
        ('Inbox', 'File Drop Zone'),
        ('Rejected', 'Rejected Items'),
        ('Temp', 'Temporary Files')
    ]

    all_exist = True
    for dirname, description in dirs:
        dirpath = VAULT_ROOT / dirname
        if not check_directory_exists(dirpath, description):
            all_exist = False
            # Create missing directories
            try:
                dirpath.mkdir(exist_ok=True)
                print_info(f"  Created directory: {dirname}/")
            except Exception as e:
                print_error(f"  Failed to create: {e}")

    return all_exist

def check_configuration():
    """Check if configuration files exist"""
    config_files = [
        ('.claude.json', 'MCP Configuration'),
        ('requirements.txt', 'Python Dependencies'),
        ('.env', 'Environment Variables')
    ]

    all_exist = True
    for filename, description in config_files:
        filepath = VAULT_ROOT / filename
        if filepath.exists():
            print_success(f"{description}: {filename}")
        else:
            if filename == '.env':
                print_warning(f"{description}: {filename} NOT FOUND (create from .env.example)")
            else:
                print_error(f"{description}: {filename} NOT FOUND")
                all_exist = False

    return all_exist

def test_audit_logging():
    """Test audit logging system"""
    try:
        from audit_log import audit_logger

        # Test log entry
        audit_logger.log_action(
            action_type="test",
            action_name="system_verification",
            result="success",
            details={"test": True}
        )

        # Get summary
        summary = audit_logger.get_today_summary()

        print_success(f"Audit logging: Working (logged {summary['total_actions']} actions today)")
        return True
    except Exception as e:
        print_error(f"Audit logging: FAILED - {e}")
        return False

def check_node_installed():
    """Check if Node.js is installed"""
    try:
        result = subprocess.run(['node', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            version = result.stdout.strip()
            print_success(f"Node.js: {version}")
            return True
        else:
            print_error("Node.js: NOT FOUND")
            return False
    except FileNotFoundError:
        print_error("Node.js: NOT FOUND")
        return False

def main():
    """Run all verification checks"""
    print_header("GOLD TIER SYSTEM VERIFICATION")

    results = {}

    # Python version
    print_header("Python Environment")
    results['python_version'] = check_python_version()
    results['python_deps'] = check_python_dependencies()
    results['node'] = check_node_installed()

    # Core files
    print_header("Core System Files")
    results['core_files'] = check_core_files()

    # Directories
    print_header("Directory Structure")
    results['directories'] = check_directories()

    # Configuration
    print_header("Configuration Files")
    results['configuration'] = check_configuration()

    # MCP Servers
    print_header("MCP Servers")
    results['mcp_servers'] = check_mcp_servers()

    # Agent Skills
    print_header("Agent Skills")
    results['agent_skills'] = check_agent_skills()

    # Documentation
    print_header("Documentation")
    results['documentation'] = check_documentation()

    # Audit Logging
    print_header("Audit Logging Test")
    results['audit_logging'] = test_audit_logging()

    # Summary
    print_header("VERIFICATION SUMMARY")

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    print(f"\nPassed: {passed}/{total} checks")

    if passed == total:
        print_success("\nALL CHECKS PASSED - SYSTEM READY FOR PRODUCTION")
        return 0
    else:
        failed = [k for k, v in results.items() if not v]
        print_error(f"\nFAILED CHECKS: {', '.join(failed)}")
        print_info("\nPlease fix the issues above before proceeding.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
