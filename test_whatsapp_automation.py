#!/usr/bin/env python3
"""
Quick Test - WhatsApp Automation System
Tests the automation without requiring actual WhatsApp messages
"""

import os
import sys
from pathlib import Path
from datetime import datetime

VAULT_ROOT = Path(__file__).parent
NEEDS_ACTION = VAULT_ROOT / "Needs_Action"
APPROVED = VAULT_ROOT / "Approved"

def create_test_message():
    """Create a test WhatsApp message in Needs_Action"""
    NEEDS_ACTION.mkdir(exist_ok=True)

    test_file = NEEDS_ACTION / f"WHATSAPP_TEST_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"

    content = f"""---
type: whatsapp
from: Test Contact
received: {datetime.now().isoformat()}
priority: high
status: pending
---

## Message Content

Hi! Can you send me the invoice for last month? This is urgent.

## Suggested Actions

- [ ] Reply
- [ ] Flag for follow-up
"""

    with open(test_file, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"✅ Created test message: {test_file.name}")
    print(f"   Location: {test_file}")
    return test_file

def create_test_approval():
    """Create a test approval file"""
    APPROVED.mkdir(exist_ok=True)

    test_file = APPROVED / f"WHATSAPP_ACTION_TEST_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"

    content = f"""---
type: whatsapp_send
to_chat: Test Contact
from_file: WHATSAPP_TEST.md
priority: high
created: {datetime.now().isoformat()}
requires_approval: true
approval_date: {datetime.now().isoformat()}
approver: test_user
---

## Drafted Reply

Thanks for your message! I'll prepare the invoice and send it to you shortly.

## Original Message

Hi! Can you send me the invoice for last month? This is urgent.

## Instructions

This is a TEST file. The automation will process this in DRY_RUN mode.
"""

    with open(test_file, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"✅ Created test approval: {test_file.name}")
    print(f"   Location: {test_file}")
    return test_file

def main():
    print("=" * 60)
    print("WhatsApp Automation - Quick Test")
    print("=" * 60)
    print()

    print("This will create test files to verify the automation works.")
    print()

    choice = input("What would you like to test?\n"
                   "1. Test message processing (Needs_Action  Pending_Approval)\n"
                   "2. Test message sending (Approved → Done)\n"
                   "3. Both\n"
                   "Choice (1/2/3): ").strip()

    print()

    if choice in ['1', '3']:
        print("[Test 1] Creating test message in Needs_Action...")
        create_test_message()
        print()
        print("Next steps:")
        print("  1. Run: python whatsapp_automation_loop.py --once --dry-run")
        print("  2. Check Pending_Approval/ for drafted reply")
        print()

    if choice in ['2', '3']:
        print("[Test 2] Creating test approval in Approved...")
        create_test_approval()
        print()
        print("Next steps:")
        print("  1. Run: python whatsapp_automation_loop.py --once --dry-run")
        print("  2. Check logs for send simulation")
        print()

    if choice not in ['1', '2', '3']:
        print("Invalid choice. Exiting.")
        return

    print("=" * 60)
    print("Test files created!")
    print("=" * 60)
    print()
    print("To run the automation:")
    print("  python whatsapp_automation_loop.py --once --dry-run")
    print()
    print("To view results:")
    print("  ls Pending_Approval/")
    print("  ls Done/")
    print("  cat Logs/$(date +%Y-%m-%d)_whatsapp_automation.log")
    print()

if __name__ == "__main__":
    main()
