# WhatsApp Watcher - Simplified Version with Universal Selectors
# Uses role-based and generic selectors that work across WhatsApp Web versions

from playwright.sync_api import sync_playwright
import os
import time
import json
import logging
from datetime import datetime
from pathlib import Path

# Configuration
VAULT_ROOT = Path(__file__).parent
SECURE_DIR = VAULT_ROOT / "secure"
SESSION_DIR = SECURE_DIR / "whatsapp_session"
NEEDS_ACTION_DIR = VAULT_ROOT / "Needs_Action"
LOGS_DIR = VAULT_ROOT / "Logs"
POLL_INTERVAL = 30

PRIORITY_KEYWORDS = ["urgent", "asap", "invoice", "payment", "help", "urgent payment"]

# Setup
SESSION_DIR.mkdir(parents=True, exist_ok=True)
NEEDS_ACTION_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)

def setup_logging():
    log_file = LOGS_DIR / f"{datetime.now().strftime('%Y-%m-%d')}_whatsapp_watcher.log"
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )

def create_action_file(chat_name, message_text, timestamp):
    """Create action file for priority message"""
    try:
        sanitized_name = "".join(c for c in chat_name if c.isalnum() or c in (' ', '_')).strip()[:30]
        filename = f"WHATSAPP_{sanitized_name}_{timestamp.strftime('%Y%m%d_%H%M%S')}.md"
        filepath = NEEDS_ACTION_DIR / filename

        priority = "high" if any(kw in message_text.lower() for kw in ["urgent", "payment", "asap"]) else "medium"

        content = f"""---
type: whatsapp
from: {chat_name}
received: {timestamp.isoformat()}
priority: {priority}
status: pending
---

## Message Content

{message_text}

## Suggested Actions

- [ ] Reply
- [ ] Flag
"""
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        logging.info(f"✓ Created action file: {filename}")
        return True
    except Exception as e:
        logging.error(f"Error creating action file: {e}")
        return False

def check_messages_simple(page):
    """Simplified message checking using universal selectors"""
    try:
        logging.info("Checking for priority messages...")

        # Get all text content from the chat list
        chat_list_text = page.evaluate("""() => {
            const paneS ide = document.querySelector('#pane-side');
            if (!paneSide) return [];

            // Get all divs that might be chats
            const allDivs = paneSide.querySelectorAll('div');
            const results = [];

            allDivs.forEach(div => {
                const text = div.innerText;
                if (text && text.length > 5 && text.length < 500) {
                    // Check if it contains priority keywords
                    const lowerText = text.toLowerCase();
                    if (lowerText.includes('urgent') ||
                        lowerText.includes('asap') ||
                        lowerText.includes('invoice') ||
                        lowerText.includes('payment') ||
                        lowerText.includes('help')) {
                        results.push(text);
                    }
                }
            });

            return [...new Set(results)]; // Remove duplicates
        }""")

        if chat_list_text and len(chat_list_text) > 0:
            logging.info(f"Found {len(chat_list_text)} potential priority messages")

            for text in chat_list_text[:5]:  # Process first 5
                # Extract chat name (usually first line)
                lines = text.split('\n')
                chat_name = lines[0] if lines else "Unknown"
                message_text = '\n'.join(lines[1:]) if len(lines) > 1 else text

                logging.info(f"Priority message from {chat_name}: {message_text[:50]}...")
                create_action_file(chat_name, message_text, datetime.now())

            return len(chat_list_text)
        else:
            logging.info("No priority messages found")
            return 0

    except Exception as e:
        logging.error(f"Error checking messages: {e}")
        return 0

def main():
    setup_logging()
    logging.info("Starting WhatsApp Watcher (Simplified Version)...")

    with sync_playwright() as p:
        # Launch with persistent context
        context = p.chromium.launch_persistent_context(
            user_data_dir=str(SESSION_DIR),
            headless=False
        )

        page = context.pages[0] if context.pages else context.new_page()

        logging.info("Navigating to WhatsApp Web...")
        page.goto("https://web.whatsapp.com")

        # Wait for login
        logging.info("Waiting for WhatsApp to load...")
        time.sleep(15)

        # Check if logged in
        if page.query_selector('#pane-side'):
            logging.info("✓ WhatsApp Web loaded successfully")
        else:
            logging.warning("Please scan QR code if shown...")
            time.sleep(30)

        logging.info("Starting message monitoring...")
        logging.info(f"Polling every {POLL_INTERVAL} seconds")
        logging.info("Press Ctrl+C to stop")

        try:
            while True:
                check_messages_simple(page)
                time.sleep(POLL_INTERVAL)

        except KeyboardInterrupt:
            logging.info("Watcher stopped by user")
        finally:
            context.close()

if __name__ == "__main__":
    main()
