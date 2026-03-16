"""
WhatsApp Watcher - Monitors WhatsApp Web for important messages
Polls every 30 seconds for unread messages with priority keywords
"""
import os
import json
import time
import logging
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

# Setup logging
def setup_logging():
    log_dir = "Logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    log_filename = f"{log_dir}/{datetime.now().strftime('%Y-%m-%d')}_whatsapp_watcher.log"

    # Create handlers with proper encoding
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

    # Suppress playwright logs
    logging.getLogger('playwright').setLevel(logging.ERROR)

# Priority keywords to watch for
PRIORITY_KEYWORDS = [
    'urgent', 'asap', 'invoice', 'payment', 'help',
    'urgent payment', 'emergency', 'immediately', 'critical',
    'invoice bhej do', 'jaldi', 'share invoice'
]

SESSION_DIR = 'secure/whatsapp_session'
PROCESSED_FILE = 'secure/whatsapp_processed.json'

def load_processed_messages():
    """Load previously processed message IDs"""
    if os.path.exists(PROCESSED_FILE):
        with open(PROCESSED_FILE, 'r') as f:
            return set(json.load(f))
    return set()

def save_processed_messages(processed_ids):
    """Save processed message IDs"""
    os.makedirs(os.path.dirname(PROCESSED_FILE), exist_ok=True)
    with open(PROCESSED_FILE, 'w') as f:
        json.dump(list(processed_ids), f)

def determine_priority(text):
    """Determine message priority based on keywords"""
    text_lower = text.lower()

    high_priority_keywords = ['urgent', 'asap', 'payment', 'invoice', 'emergency', 'critical']
    for keyword in high_priority_keywords:
        if keyword in text_lower:
            return 'high'

    medium_priority_keywords = ['help', 'important', 'please', 'need']
    for keyword in medium_priority_keywords:
        if keyword in text_lower:
            return 'medium'

    return 'low'

def create_action_item(chat_name, message_text, timestamp, priority):
    """Create action item markdown file for WhatsApp message"""
    folder = "Needs_Action"
    if not os.path.exists(folder):
        os.makedirs(folder)

    # Create safe filename from timestamp
    safe_timestamp = timestamp.replace(':', '-').replace(' ', '_')
    filename = f"{folder}/WHATSAPP_{safe_timestamp}.md"

    content = f"""---
type: whatsapp
from: {chat_name}
received: {timestamp}
priority: {priority}
status: pending
---

## Message Content
{message_text}

## Suggested Actions
- [ ] Reply
- [ ] Flag for follow-up
- [ ] Archive
"""

    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)

    logging.info(f"Created action item for WhatsApp message from: {chat_name}")

def check_for_priority_messages(page, processed_ids):
    """Check for unread messages with priority keywords"""
    try:
        # Wait for chat list to load
        try:
            page.wait_for_selector('#pane-side', timeout=10000)
        except:
            page.wait_for_selector('#side', timeout=5000)

        # Try multiple selector strategies since WhatsApp changes frequently
        # Strategy 1: Look for elements with aria-label containing "unread"
        unread_elements = page.query_selector_all('[aria-label*="unread"]')
        logging.info(f"DEBUG: Found {len(unread_elements)} elements with 'unread' in aria-label")

        # Strategy 2: Get all chat elements (divs in the chat list)
        all_chats = page.query_selector_all('#pane-side > div > div > div')
        logging.info(f"DEBUG: Found {len(all_chats)} potential chat elements")

        new_messages_found = 0
        unread_count = 0

        # Process chats that have unread indicators
        for chat in all_chats[:20]:  # Limit to first 20 to avoid processing too many
            try:
                # Check if this chat has unread messages by looking for aria-label with "unread"
                unread_indicator = chat.query_selector('[aria-label*="unread"]')
                if not unread_indicator:
                    continue

                unread_count += 1

                # Try to get chat name - look for span elements with title attribute
                chat_name = "Unknown"
                name_elem = chat.query_selector('span[title]')
                if name_elem:
                    chat_name = name_elem.get_attribute('title') or name_elem.inner_text()

                # Try multiple strategies to get message text
                message_text = ""

                # Strategy 1: Look for data-testid="last-msg-text" or similar
                msg_elem = chat.query_selector('[data-testid*="msg"]')
                if msg_elem:
                    message_text = msg_elem.inner_text().strip()

                # Strategy 2: If that fails, look for spans and filter intelligently
                if not message_text:
                    message_spans = chat.query_selector_all('span')

                    # Collect all span texts with metadata
                    span_data = []
                    for span in message_spans:
                        text = span.inner_text().strip()
                        if text and len(text) > 2:
                            span_data.append({
                                'text': text,
                                'length': len(text)
                            })

                    # DEBUG: Show all spans found
                    logging.info(f"DEBUG: Found {len(span_data)} spans in chat '{chat_name}':")
                    for idx, data in enumerate(span_data):
                        logging.info(f"  Span {idx+1}: '{data['text'][:60]}' (len={data['length']})")

                    # Find the message text (not the chat name, not timestamps)
                    for data in span_data:
                        text = data['text']

                        # Skip if it's the chat name
                        if text == chat_name or text in chat_name or chat_name in text:
                            logging.info(f"  -> Skipping '{text[:30]}' (matches chat name)")
                            continue

                        # Skip if it looks like a timestamp
                        # Patterns: "10:32 PM", "10:32", "Yesterday", "Today"
                        if any(indicator in text.upper() for indicator in ['AM', 'PM', 'YESTERDAY', 'TODAY']):
                            logging.info(f"  -> Skipping '{text[:30]}' (timestamp indicator)")
                            continue
                        if len(text) < 10 and ':' in text:  # Short text with colon is likely time
                            logging.info(f"  -> Skipping '{text[:30]}' (short with colon)")
                            continue

                        # Skip very short texts (likely badges or icons)
                        if len(text) < 5:
                            logging.info(f"  -> Skipping '{text[:30]}' (too short)")
                            continue

                        # This should be the message preview
                        logging.info(f"  -> SELECTED as message: '{text[:60]}'")
                        message_text = text
                        break

                if not message_text:
                    logging.info(f"DEBUG: Chat '{chat_name}' has no readable message text")
                    continue

                logging.info(f"DEBUG: Unread chat '{chat_name}': '{message_text[:100]}'")

                # Check if message contains priority keywords
                has_priority_keyword = any(
                    keyword in message_text.lower()
                    for keyword in PRIORITY_KEYWORDS
                )

                if not has_priority_keyword:
                    logging.info(f"DEBUG: No priority keywords found in message from '{chat_name}'")
                    continue

                logging.info(f"DEBUG: PRIORITY MESSAGE DETECTED from '{chat_name}'!")

                # Create unique message ID
                message_id = f"{chat_name}_{message_text[:50]}"

                if message_id in processed_ids:
                    continue

                # Get timestamp
                timestamp = datetime.now().isoformat()

                # Determine priority
                priority = determine_priority(message_text)

                # Create action item
                create_action_item(chat_name, message_text, timestamp, priority)

                # Mark as processed
                processed_ids.add(message_id)
                save_processed_messages(processed_ids)

                new_messages_found += 1
                logging.info(f"Found priority message from {chat_name}: {message_text[:50]}...")

            except Exception as e:
                logging.error(f"Error processing chat: {str(e)}")
                continue

        logging.info(f"DEBUG: Total unread chats: {unread_count}")

        if new_messages_found == 0:
            logging.info("No new priority messages found")
        else:
            logging.info(f"Found {new_messages_found} new priority messages")

        return new_messages_found

    except Exception as e:
        logging.error(f"Error checking messages: {str(e)}")
        return 0

def main():
    setup_logging()
    logging.info("Starting WhatsApp Watcher...")

    # Load processed message IDs
    processed_ids = load_processed_messages()
    logging.info(f"Loaded {len(processed_ids)} previously processed message IDs")

    # Ensure session directory exists
    os.makedirs(SESSION_DIR, exist_ok=True)

    with sync_playwright() as p:
        # Launch browser
        logging.info("Launching browser...")
        browser = p.chromium.launch(
            headless=False,  # Keep visible for QR code scan
            channel='chrome'
        )

        # Create persistent context
        context_path = os.path.join(SESSION_DIR, 'context')

        try:
            if os.path.exists(os.path.join(context_path, 'state.json')):
                context = browser.new_context(
                    storage_state=os.path.join(context_path, 'state.json'),
                    viewport={'width': 1280, 'height': 720}
                )
                logging.info("Loaded saved WhatsApp session")
            else:
                context = browser.new_context(
                    viewport={'width': 1280, 'height': 720}
                )
                logging.info("No saved session - will need to scan QR code")
        except Exception as e:
            logging.warning(f"Could not load session: {str(e)}")
            context = browser.new_context(
                viewport={'width': 1280, 'height': 720}
            )

        page = context.new_page()

        # Navigate to WhatsApp Web
        logging.info("Navigating to WhatsApp Web...")
        page.goto('https://web.whatsapp.com')

        # Wait for either QR code or chat list
        logging.info("Waiting for WhatsApp to load...")
        try:
            # Try to wait for chat list (means already logged in)
            page.wait_for_selector('[data-testid="chat"]', timeout=15000)
            logging.info("Already logged in to WhatsApp Web")
        except PlaywrightTimeout:
            # QR code is showing
            logging.info("=" * 60)
            logging.info("FIRST TIME SETUP")
            logging.info("=" * 60)
            logging.info("Please scan the QR code in the browser window")
            logging.info("Waiting for login...")

            # Wait for chat list after QR scan - use ID selector (more reliable)
            try:
                page.wait_for_selector('#pane-side', timeout=600000)  # 10 minutes
                logging.info("Successfully logged in!")
            except Exception as e:
                logging.warning(f"Primary selector (#pane-side) failed: {e}")
                logging.info("Trying alternative selector...")
                try:
                    # Try alternative selector
                    page.wait_for_selector('#side', timeout=10000)
                    logging.info("Successfully logged in (alternative selector)!")
                except Exception as e2:
                    logging.error(f"Could not detect login. Please check if WhatsApp Web loaded correctly.")
                    logging.error(f"Error: {e2}")
                    # Continue anyway - maybe it's loaded
                    logging.info("Continuing anyway...")

        # Save session
        if not os.path.exists(context_path):
            os.makedirs(context_path, exist_ok=True)

        context.storage_state(path=os.path.join(context_path, 'state.json'))
        logging.info("Session saved")

        # Main polling loop
        logging.info("Starting message monitoring (polling every 30 seconds)...")
        logging.info("Press Ctrl+C to stop")

        while True:
            try:
                # Check for priority messages
                check_for_priority_messages(page, processed_ids)

                # Wait 30 seconds before next check
                time.sleep(30)

            except KeyboardInterrupt:
                logging.info("WhatsApp Watcher stopped by user")
                break
            except Exception as e:
                logging.error(f"Error in main loop: {str(e)}")
                logging.info("Retrying in 60 seconds...")
                time.sleep(60)

                # Try to recover
                try:
                    page.reload()
                    page.wait_for_selector('#pane-side', timeout=30000)
                except Exception as retry_error:
                    logging.error(f"Could not recover: {str(retry_error)}")
                    logging.info("Restarting browser...")
                    browser.close()
                    break

        browser.close()
        logging.info("WhatsApp Watcher stopped")

if __name__ == "__main__":
    """
    To install dependencies:
    pip install playwright
    playwright install chromium

    To run:
    python whatsapp_watcher.py

    First run: Scan QR code in browser window
    Subsequent runs: Will use saved session
    """
    main()
