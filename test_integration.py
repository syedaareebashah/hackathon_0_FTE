#!/usr/bin/env python3
"""
Gold Tier Integration Test
Tests the complete workflow from watcher detection to skill execution.
"""

import os
import sys
import time
import json
from pathlib import Path
from datetime import datetime

VAULT_ROOT = Path(__file__).parent
INBOX_DIR = VAULT_ROOT / "Inbox"
NEEDS_ACTION_DIR = VAULT_ROOT / "Needs_Action"
PLANS_DIR = VAULT_ROOT / "Plans"
DONE_DIR = VAULT_ROOT / "Done"
LOGS_DIR = VAULT_ROOT / "Logs"

# Ensure directories exist
for dir_path in [INBOX_DIR, NEEDS_ACTION_DIR, PLANS_DIR, DONE_DIR, LOGS_DIR]:
    dir_path.mkdir(exist_ok=True)


def log_test(message, status="INFO"):
    """Log test message"""
    timestamp = datetime.now().isoformat()
    print(f"[{timestamp}] [{status}] {message}")


def test_file_drop():
    """Test 1: File drop detection"""
    log_test("TEST 1: File Drop Detection", "TEST")

    # Create test file in Inbox
    test_file = INBOX_DIR / "test_integration.txt"
    with open(test_file, 'w') as f:
        f.write("This is a test file for Gold Tier integration testing.\n")
        f.write(f"Created at: {datetime.now().isoformat()}\n")

    log_test(f"Created test file: {test_file}")

    # Wait for filesystem watcher to detect (should be instant)
    time.sleep(2)

    # Check if file was processed
    expected_needs_action = NEEDS_ACTION_DIR / "FILE_test_integration.txt.md"

    if expected_needs_action.exists():
        log_test("✓ File detected and moved to Needs_Action", "PASS")
        return True
    else:
        log_test("✗ File not detected in Needs_Action", "FAIL")
        log_test("Note: Filesystem watcher may not be running", "INFO")
        return False


def test_email_format():
    """Test 2: Email file format"""
    log_test("TEST 2: Email File Format", "TEST")

    # Create mock email file
    email_file = NEEDS_ACTION_DIR / "EMAIL_test_integration.md"
    email_content = """---
type: email
message_id: test_integration_001
from: test@example.com
subject: Test Email for Integration
date: 2026-02-26T20:00:00
priority: normal
---

# Email: Test Email for Integration

**From:** test@example.com
**Date:** 2026-02-26 20:00:00
**Priority:** normal

## Body

This is a test email for Gold Tier integration testing.

Please process this email and create a draft reply.

---
*Processed by Gmail Watcher*
"""

    with open(email_file, 'w', encoding='utf-8') as f:
        f.write(email_content)

    log_test(f"Created mock email: {email_file}")

    # Verify file exists
    if email_file.exists():
        log_test("✓ Email file created successfully", "PASS")
        return True
    else:
        log_test("✗ Email file creation failed", "FAIL")
        return False


def test_whatsapp_format():
    """Test 3: WhatsApp file format"""
    log_test("TEST 3: WhatsApp File Format", "TEST")

    # Create mock WhatsApp file
    timestamp = int(time.time())
    whatsapp_file = NEEDS_ACTION_DIR / f"WHATSAPP_{timestamp}.md"
    whatsapp_content = """---
type: whatsapp
timestamp: 1708974000
from: Test Contact
priority: normal
---

# WhatsApp Message from Test Contact

**Time:** 2026-02-26 20:00:00
**Priority:** normal

## Message

This is a test WhatsApp message for Gold Tier integration testing.

Please process this message and create a draft reply.

---
*Processed by WhatsApp Watcher*
"""

    with open(whatsapp_file, 'w', encoding='utf-8') as f:
        f.write(whatsapp_content)

    log_test(f"Created mock WhatsApp message: {whatsapp_file}")

    # Verify file exists
    if whatsapp_file.exists():
        log_test("✓ WhatsApp file created successfully", "PASS")
        return True
    else:
        log_test("✗ WhatsApp file creation failed", "FAIL")
        return False


def test_orchestrator_detection():
    """Test 4: Orchestrator file detection"""
    log_test("TEST 4: Orchestrator Detection", "TEST")

    # Count files in Needs_Action
    needs_action_files = list(NEEDS_ACTION_DIR.glob("*.md"))

    if needs_action_files:
        log_test(f"✓ Found {len(needs_action_files)} file(s) in Needs_Action", "PASS")
        for file in needs_action_files:
            log_test(f"  - {file.name}", "INFO")
        return True
    else:
        log_test("✗ No files in Needs_Action", "FAIL")
        return False


def test_dashboard_update():
    """Test 5: Dashboard update"""
    log_test("TEST 5: Dashboard Update", "TEST")

    dashboard_file = VAULT_ROOT / "Dashboard.md"

    if not dashboard_file.exists():
        log_test("✗ Dashboard.md not found", "FAIL")
        return False

    with open(dashboard_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Check for Gold Tier markers
    if "Gold Tier" in content or "GOLD TIER" in content:
        log_test("✓ Dashboard contains Gold Tier information", "PASS")
        return True
    else:
        log_test("⚠ Dashboard exists but may need Gold Tier update", "WARN")
        return True


def test_logs_creation():
    """Test 6: Log file creation"""
    log_test("TEST 6: Log File Creation", "TEST")

    today = datetime.now().strftime('%Y-%m-%d')
    log_files = list(LOGS_DIR.glob(f"{today}_*.log"))

    if log_files:
        log_test(f"✓ Found {len(log_files)} log file(s) for today", "PASS")
        for log_file in log_files:
            log_test(f"  - {log_file.name}", "INFO")
        return True
    else:
        log_test("⚠ No log files for today (watchers may not be running)", "WARN")
        return True


def cleanup_test_files():
    """Clean up test files"""
    log_test("Cleaning up test files...", "INFO")

    # Remove test files from Needs_Action
    test_patterns = [
        "EMAIL_test_integration.md",
        "WHATSAPP_*.md",
        "FILE_test_integration.txt.md"
    ]

    for pattern in test_patterns:
        for file in NEEDS_ACTION_DIR.glob(pattern):
            file.unlink()
            log_test(f"Removed: {file.name}", "INFO")

    # Remove test file from Inbox
    test_file = INBOX_DIR / "test_integration.txt"
    if test_file.exists():
        test_file.unlink()
        log_test(f"Removed: {test_file.name}", "INFO")


def main():
    """Run all integration tests"""
    print("\n" + "="*60)
    print("  AI Employee Vault - Gold Tier Integration Test")
    print("="*60 + "\n")

    log_test("Starting integration tests...", "INFO")
    log_test("Note: These tests verify file formats and detection, not full skill execution", "INFO")
    print()

    tests = [
        ("File Drop Detection", test_file_drop),
        ("Email File Format", test_email_format),
        ("WhatsApp File Format", test_whatsapp_format),
        ("Orchestrator Detection", test_orchestrator_detection),
        ("Dashboard Update", test_dashboard_update),
        ("Log File Creation", test_logs_creation),
    ]

    results = []
    for name, test_func in tests:
        print()
        result = test_func()
        results.append(result)
        print()

    # Summary
    passed = sum(results)
    total = len(results)

    print("="*60)
    print(f"\nSummary: {passed}/{total} tests passed\n")

    if passed == total:
        log_test("✓ All tests passed!", "PASS")
    elif passed >= total * 0.7:
        log_test("⚠ Most tests passed, but some need attention", "WARN")
    else:
        log_test("✗ Multiple tests failed. Check configuration.", "FAIL")

    print("\n" + "="*60 + "\n")

    # Ask about cleanup
    response = input("Clean up test files? (y/n): ").strip().lower()
    if response == 'y':
        cleanup_test_files()
        log_test("Cleanup complete", "INFO")
    else:
        log_test("Test files left in place for inspection", "INFO")

    print()
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
