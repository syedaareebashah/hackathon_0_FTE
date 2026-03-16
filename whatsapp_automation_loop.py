#!/usr/bin/env python3
"""
WhatsApp Automation Loop - Autonomous Message Processing & Sending

This script continuously monitors:
1. /Needs_Action/ - Processes incoming WhatsApp messages, drafts replies
2. /Approved/ - Sends approved WhatsApp messages via MCP

Works in conjunction with whatsapp_watcher.py which detects incoming messages.

Usage:
    python whatsapp_automation_loop.py
    python whatsapp_automation_loop.py --interval 10  # Check every 10 seconds
    python whatsapp_automation_loop.py --dry-run      # Test mode, no actual sending
"""

import os
import sys
import json
import time
import logging
import argparse
from datetime import datetime
from pathlib import Path
import subprocess
import re
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

# Configuration
VAULT_ROOT = Path(__file__).parent
NEEDS_ACTION_DIR = VAULT_ROOT / "Needs_Action"
APPROVED_DIR = VAULT_ROOT / "Approved"
PENDING_APPROVAL_DIR = VAULT_ROOT / "Pending_Approval"
DONE_DIR = VAULT_ROOT / "Done"
REJECTED_DIR = VAULT_ROOT / "Rejected"
LOGS_DIR = VAULT_ROOT / "Logs"
PLANS_DIR = VAULT_ROOT / "Plans"
SESSION_DIR = VAULT_ROOT / "secure" / "whatsapp_session"

# State tracking
STATE_FILE = VAULT_ROOT / "Temp" / "whatsapp_automation_state.json"
PROCESSED_TRACKING = VAULT_ROOT / "Temp" / "whatsapp_automation_processed.json"

# Global browser context
browser_context = None
browser_page = None

# Ensure directories exist
for directory in [NEEDS_ACTION_DIR, APPROVED_DIR, PENDING_APPROVAL_DIR,
                  DONE_DIR, REJECTED_DIR, LOGS_DIR, PLANS_DIR, VAULT_ROOT / "Temp"]:
    directory.mkdir(exist_ok=True)


def setup_logging():
    """Setup logging to file and console"""
    log_filename = LOGS_DIR / f"{datetime.now().strftime('%Y-%m-%d')}_whatsapp_automation.log"

    # Create handlers
    file_handler = logging.FileHandler(log_filename, encoding='utf-8')
    console_handler = logging.StreamHandler()

    # Set format
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        handlers=[file_handler, console_handler]
    )


def load_processed_files():
    """Load list of already processed files"""
    if PROCESSED_TRACKING.exists():
        with open(PROCESSED_TRACKING, 'r', encoding='utf-8') as f:
            return set(json.load(f))
    return set()


def save_processed_files(processed_set):
    """Save list of processed files"""
    with open(PROCESSED_TRACKING, 'w', encoding='utf-8') as f:
        json.dump(list(processed_set), f, indent=2)


def load_state():
    """Load automation state"""
    if STATE_FILE.exists():
        with open(STATE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        'started_at': datetime.now().isoformat(),
        'total_processed': 0,
        'total_sent': 0,
        'total_errors': 0
    }


def save_state(state):
    """Save automation state"""
    state['last_updated'] = datetime.now().isoformat()
    with open(STATE_FILE, 'w', encoding='utf-8') as f:
        json.dump(state, f, indent=2)


def parse_frontmatter(file_path):
    """Parse YAML frontmatter from markdown file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Extract frontmatter
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                frontmatter_text = parts[1].strip()
                body = parts[2].strip()

                # Simple YAML parsing (key: value)
                metadata = {}
                for line in frontmatter_text.split('\n'):
                    if ':' in line:
                        key, value = line.split(':', 1)
                        metadata[key.strip()] = value.strip()

                return metadata, body

        return {}, content

    except Exception as e:
        logging.error(f"Error parsing {file_path}: {e}")
        return {}, ""


def process_needs_action_file(file_path, dry_run=False):
    """Process a WhatsApp message from Needs_Action folder"""
    try:
        logging.info(f"Processing: {file_path.name}")

        # Parse the file
        metadata, body = parse_frontmatter(file_path)

        # Check if it's a WhatsApp message
        if metadata.get('type') != 'whatsapp':
            logging.debug(f"Skipping {file_path.name} - not a WhatsApp message")
            return False

        # Extract message details
        from_contact = metadata.get('from', 'Unknown')
        priority = metadata.get('priority', 'medium')
        received = metadata.get('received', 'Unknown')

        logging.info(f"  From: {from_contact}")
        logging.info(f"  Priority: {priority}")

        # Create action plan
        plan_filename = f"WHATSAPP_PLAN_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        plan_path = PLANS_DIR / plan_filename

        plan_content = f"""---
type: whatsapp_plan
source_file: {file_path.name}
from: {from_contact}
priority: {priority}
created: {datetime.now().isoformat()}
status: pending
---

# WhatsApp Message Action Plan

## Original Message
**From**: {from_contact}
**Received**: {received}
**Priority**: {priority}

{body}

## Action Items
- [ ] Review message content
- [ ] Draft appropriate reply
- [ ] Get approval if needed
- [ ] Send reply

## Notes
Auto-generated by whatsapp_automation_loop.py
"""

        if not dry_run:
            with open(plan_path, 'w', encoding='utf-8') as f:
                f.write(plan_content)
            logging.info(f"  Created plan: {plan_filename}")

        # Draft reply (simple template for now)
        # In production, this would use Claude to generate contextual replies
        draft_reply = draft_simple_reply(from_contact, body, priority)

        # Create approval file
        approval_filename = f"WHATSAPP_ACTION_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        approval_path = PENDING_APPROVAL_DIR / approval_filename

        approval_content = f"""---
type: whatsapp_send
to_chat: {from_contact}
from_file: {file_path.name}
priority: {priority}
created: {datetime.now().isoformat()}
requires_approval: true
---

## Drafted Reply

{draft_reply}

## Original Message

{body}

## Instructions

To approve and send:
1. Review the drafted reply above
2. Edit if needed
3. Move this file to /Approved/ folder

To reject:
1. Move this file to /Rejected/ folder
"""

        if not dry_run:
            with open(approval_path, 'w', encoding='utf-8') as f:
                f.write(approval_content)
            logging.info(f"  Created approval file: {approval_filename}")

            # Move original to Done
            done_path = DONE_DIR / file_path.name
            file_path.rename(done_path)
            logging.info(f"  Moved to Done: {file_path.name}")
        else:
            logging.info(f"  [DRY RUN] Would create approval file: {approval_filename}")

        return True

    except Exception as e:
        logging.error(f"Error processing {file_path.name}: {e}")
        return False


def draft_simple_reply(from_contact, message_body, priority):
    """Draft a simple reply based on message content"""
    # Simple keyword-based reply generation
    message_lower = message_body.lower()

    if 'invoice' in message_lower:
        return f"Thanks for your message! I'll prepare the invoice and send it to you shortly."

    elif 'payment' in message_lower:
        return f"Thank you for reaching out regarding payment. I'll review this and get back to you soon."

    elif 'urgent' in message_lower or priority == 'high':
        return f"I've received your urgent message and will address this as a priority. I'll get back to you shortly."

    elif 'help' in message_lower:
        return f"Thanks for contacting me. I'm here to help! Let me review your request and I'll respond soon."

    else:
        return f"Thanks for your message! I've received it and will get back to you soon."


def init_browser():
    """Initialize browser context for WhatsApp Web"""
    global browser_context, browser_page

    if browser_context and browser_page:
        return True

    try:
        logging.info("Initializing browser for WhatsApp Web...")
        playwright = sync_playwright().start()

        # Use persistent context to maintain WhatsApp Web session
        browser_context = playwright.chromium.launch_persistent_context(
            str(SESSION_DIR),
            headless=False,
            args=['--no-sandbox']
        )

        browser_page = browser_context.pages[0] if browser_context.pages else browser_context.new_page()

        logging.info("Browser initialized successfully")
        return True

    except Exception as e:
        logging.error(f"Failed to initialize browser: {e}")
        return False


def send_whatsapp_message(to_chat, message_text):
    """Send WhatsApp message using Playwright"""
    global browser_context, browser_page

    try:
        # Initialize browser if needed
        if not browser_context or not browser_page:
            if not init_browser():
                logging.error("Failed to initialize browser")
                return False

        # Navigate to WhatsApp Web if not already there
        if not browser_page.url.startswith('https://web.whatsapp.com'):
            logging.info("Navigating to WhatsApp Web...")
            browser_page.goto('https://web.whatsapp.com', wait_until='domcontentloaded', timeout=30000)

        # Wait for WhatsApp to load (check for chat list)
        try:
            browser_page.wait_for_selector('div[data-testid="chat-list"]', timeout=15000)
            logging.info("WhatsApp Web loaded successfully")
        except PlaywrightTimeout:
            logging.error("WhatsApp Web not authenticated. Please scan QR code.")
            return False

        # Search for the contact
        logging.info(f"Searching for contact: {to_chat}")
        search_box = browser_page.wait_for_selector('div[data-testid="chat-list-search"]', timeout=5000)
        search_box.click()

        search_input = browser_page.wait_for_selector('div[contenteditable="true"][data-tab="3"]', timeout=5000)
        search_input.fill(to_chat)
        browser_page.wait_for_timeout(1500)  # Wait for search results

        # Click on the first search result
        try:
            chat_result = browser_page.wait_for_selector('div[data-testid="cell-frame-container"]', timeout=5000)
            chat_result.click()
            browser_page.wait_for_timeout(1000)
            logging.info(f"Opened chat with: {to_chat}")
        except PlaywrightTimeout:
            logging.error(f"Contact not found: {to_chat}")
            return False

        # Type the message
        logging.info("Typing message...")
        message_box = browser_page.wait_for_selector('div[contenteditable="true"][data-tab="10"]', timeout=5000)
        message_box.click()
        message_box.fill(message_text)
        browser_page.wait_for_timeout(500)

        # Send the message
        logging.info("Sending message...")
        send_button = browser_page.wait_for_selector('button[data-testid="compose-btn-send"]', timeout=5000)
        send_button.click()

        # Wait to ensure message is sent
        browser_page.wait_for_timeout(2000)

        logging.info(f"✅ Message sent successfully to {to_chat}")
        return True

    except PlaywrightTimeout as e:
        logging.error(f"Timeout while sending message: {e}")
        return False
    except Exception as e:
        logging.error(f"Error sending WhatsApp message: {e}")
        return False


def draft_simple_reply(from_contact, message_body, priority):
    """Draft a simple reply based on message content"""
    # Simple keyword-based reply generation
    message_lower = message_body.lower()

    if 'invoice' in message_lower:
        return f"Thanks for your message! I'll prepare the invoice and send it to you shortly."

    elif 'payment' in message_lower:
        return f"Thank you for reaching out regarding payment. I'll review this and get back to you soon."

    elif 'urgent' in message_lower or priority == 'high':
        return f"I've received your urgent message and will address this as a priority. I'll get back to you shortly."

    elif 'help' in message_lower:
        return f"Thanks for contacting me. I'm here to help! Let me review your request and I'll respond soon."

    else:
        return f"Thanks for your message! I've received it and will get back to you soon."


def process_approved_file(file_path, dry_run=False):
    """Send an approved WhatsApp message via MCP"""
    try:
        logging.info(f"Sending: {file_path.name}")

        # Parse the file
        metadata, body = parse_frontmatter(file_path)

        # Check if it's a WhatsApp send action
        if metadata.get('type') != 'whatsapp_send':
            logging.debug(f"Skipping {file_path.name} - not a WhatsApp send action")
            return False

        # Extract send details
        to_chat = metadata.get('to_chat', '')
        priority = metadata.get('priority', 'medium')

        if not to_chat:
            logging.error(f"  Missing to_chat in {file_path.name}")
            return False

        # Extract message text (look for "## Drafted Reply" section)
        message_text = extract_drafted_reply(body)

        if not message_text:
            logging.error(f"  No drafted reply found in {file_path.name}")
            return False

        logging.info(f"  To: {to_chat}")
        logging.info(f"  Message preview: {message_text[:50]}...")

        # Check for sensitive content
        if contains_sensitive_content(message_text):
            logging.warning(f"  BLOCKED: Sensitive content detected in {file_path.name}")
            logging.warning(f"  Moving to Pending_Review for manual verification")

            if not dry_run:
                review_dir = VAULT_ROOT / "Pending_Review"
                review_dir.mkdir(exist_ok=True)
                review_path = review_dir / file_path.name
                file_path.rename(review_path)

            return False

        # Send via WhatsApp Web using Playwright
        if dry_run or os.getenv('DRY_RUN', 'true').lower() == 'true':
            logging.info(f"  [DRY RUN] Would send WhatsApp message to: {to_chat}")
            logging.info(f"  [DRY RUN] Message: {message_text[:100]}...")
            success = True
        else:
            # Actual WhatsApp Web send
            logging.info(f"  [REAL SEND] Sending WhatsApp message to: {to_chat}")
            success = send_whatsapp_message(to_chat, message_text)

        # Log the send
        log_send_action(to_chat, message_text, success, dry_run)

        # Move to Done or Rejected
        if success:
            if not dry_run:
                done_path = DONE_DIR / file_path.name
                file_path.rename(done_path)
                logging.info(f"  Moved to Done: {file_path.name}")
        else:
            if not dry_run:
                rejected_path = REJECTED_DIR / file_path.name
                file_path.rename(rejected_path)
                logging.info(f"  Moved to Rejected: {file_path.name}")

        return success

    except Exception as e:
        logging.error(f"Error sending {file_path.name}: {e}")
        return False


def extract_drafted_reply(body):
    """Extract the drafted reply from the body"""
    # Look for "## Drafted Reply" section
    lines = body.split('\n')
    in_reply_section = False
    reply_lines = []

    for line in lines:
        if '## Drafted Reply' in line:
            in_reply_section = True
            continue
        elif line.startswith('##') and in_reply_section:
            break
        elif in_reply_section and line.strip():
            reply_lines.append(line)

    return '\n'.join(reply_lines).strip()


def contains_sensitive_content(text):
    """Check if message contains sensitive content that shouldn't be auto-sent"""
    text_lower = text.lower()

    # Check for high payment amounts
    import re
    payment_pattern = r'\$\s*(\d+)'
    matches = re.findall(payment_pattern, text)
    for match in matches:
        if int(match) > 100:
            return True

    # Check for sensitive keywords
    sensitive_keywords = [
        'password', 'credential', 'account number', 'ssn', 'social security',
        'bank account', 'routing number', 'legal', 'contract', 'lawsuit'
    ]

    for keyword in sensitive_keywords:
        if keyword in text_lower:
            return True

    return False


def log_send_action(to_chat, message_text, success, dry_run):
    """Log send action to daily log file"""
    log_file = LOGS_DIR / f"{datetime.now().strftime('%Y-%m-%d')}_whatsapp_sent.log"

    status = "SUCCESS" if success else "FAILED"
    dry_run_flag = "DRY_RUN" if dry_run else "REAL"

    log_entry = f"""
[{datetime.now().isoformat()}] [{status}] [{dry_run_flag}] WhatsApp message
  To: {to_chat}
  Message: {message_text[:100]}{'...' if len(message_text) > 100 else ''}
  Length: {len(message_text)} characters
"""

    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(log_entry)


def scan_and_process(dry_run=False):
    """Scan folders and process files"""
    processed_files = load_processed_files()
    state = load_state()

    processed_count = 0
    sent_count = 0

    # Process Needs_Action folder
    whatsapp_files = sorted(NEEDS_ACTION_DIR.glob("WHATSAPP_*.md"))
    for file_path in whatsapp_files:
        if file_path.name not in processed_files:
            if process_needs_action_file(file_path, dry_run):
                processed_files.add(file_path.name)
                processed_count += 1
                state['total_processed'] += 1

    # Process Approved folder
    approved_files = sorted(APPROVED_DIR.glob("WHATSAPP_ACTION_*.md"))
    for file_path in approved_files:
        if file_path.name not in processed_files:
            if process_approved_file(file_path, dry_run):
                processed_files.add(file_path.name)
                sent_count += 1
                state['total_sent'] += 1

    # Save state
    save_processed_files(processed_files)
    save_state(state)

    return processed_count, sent_count


def main():
    """Main automation loop"""
    parser = argparse.ArgumentParser(description='WhatsApp Automation Loop')
    parser.add_argument('--interval', type=int, default=30,
                       help='Check interval in seconds (default: 30)')
    parser.add_argument('--dry-run', action='store_true',
                       help='Dry run mode - no actual file operations')
    parser.add_argument('--once', action='store_true',
                       help='Run once and exit (no loop)')

    args = parser.parse_args()

    setup_logging()

    logging.info("=" * 60)
    logging.info("WhatsApp Automation Loop Started")
    logging.info(f"Interval: {args.interval} seconds")
    logging.info(f"Dry Run: {args.dry_run}")
    logging.info(f"Mode: {'Single run' if args.once else 'Continuous loop'}")
    logging.info("=" * 60)

    try:
        iteration = 0
        while True:
            iteration += 1
            logging.info(f"\n--- Iteration {iteration} ---")

            processed, sent = scan_and_process(dry_run=args.dry_run)

            if processed > 0 or sent > 0:
                logging.info(f"Processed: {processed} messages, Sent: {sent} messages")
            else:
                logging.debug("No new files to process")

            if args.once:
                logging.info("Single run complete. Exiting.")
                break

            # Sleep until next check
            time.sleep(args.interval)

    except KeyboardInterrupt:
        logging.info("\n" + "=" * 60)
        logging.info("WhatsApp Automation Loop Stopped (Ctrl+C)")
        state = load_state()
        logging.info(f"Total Processed: {state.get('total_processed', 0)}")
        logging.info(f"Total Sent: {state.get('total_sent', 0)}")
        logging.info("=" * 60)
        sys.exit(0)

    except Exception as e:
        logging.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
