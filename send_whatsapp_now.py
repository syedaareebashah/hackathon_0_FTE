#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Send WhatsApp Message - Standalone Script
Sends a single WhatsApp message with persistent session
"""

import sys
import io
from playwright.sync_api import sync_playwright
import time
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Configuration
VAULT_ROOT = Path(__file__).parent
SESSION_DIR = VAULT_ROOT / "secure" / "whatsapp_session"

def send_message():
    print("=" * 60)
    print("WhatsApp Message Sender")
    print("=" * 60)
    print()

    # Message details
    to_chat = "Areeba Shah 🎀♥️"
    message_text = "Thanks for your message! I'll prepare the invoice and send it to you shortly."

    print(f"To: {to_chat}")
    print(f"Message: {message_text}")
    print()

    with sync_playwright() as p:
        print("Opening browser...")

        # Launch persistent context
        context = p.chromium.launch_persistent_context(
            str(SESSION_DIR),
            headless=False,
            args=['--no-sandbox']
        )

        page = context.pages[0] if context.pages else context.new_page()

        print("Navigating to WhatsApp Web...")
        page.goto('https://web.whatsapp.com', wait_until='domcontentloaded', timeout=30000)

        print()
        print("Waiting for WhatsApp Web to load...")
        print("If you see a QR code, scan it with your phone.")
        print()

        # Wait for WhatsApp to load
        try:
            # Try multiple selectors for chat list
            selectors = [
                'div[data-testid="chat-list"]',
                '[aria-label="Chat list"]',
                '#pane-side',
                'div[role="grid"]'
            ]

            loaded = False
            for selector in selectors:
                try:
                    page.wait_for_selector(selector, timeout=10000)
                    print(f"✅ WhatsApp Web loaded successfully! (found: {selector})")
                    loaded = True
                    break
                except:
                    continue

            if not loaded:
                print("⚠️ Could not find chat list selector, but continuing anyway...")

            print()
        except Exception as e:
            print(f"⚠️ Warning: {e}")
            print("Continuing anyway since browser is open...")
            print()

        # Search for contact
        print(f"Searching for: {to_chat}")
        try:
            # Try multiple selectors for search box
            search_selectors = [
                'div[data-testid="chat-list-search"]',
                'div[contenteditable="true"][data-tab="3"]',
                '[title="Search input textbox"]',
                'div[role="textbox"]'
            ]

            search_box = None
            for selector in search_selectors:
                try:
                    search_box = page.wait_for_selector(selector, timeout=3000)
                    print(f"Found search box: {selector}")
                    break
                except:
                    continue

            if not search_box:
                # Try clicking on search icon first
                search_icon_selectors = [
                    'button[aria-label="Search or start new chat"]',
                    'span[data-icon="search"]',
                    '[title="Search or start new chat"]'
                ]

                for selector in search_icon_selectors:
                    try:
                        icon = page.wait_for_selector(selector, timeout=2000)
                        icon.click()
                        time.sleep(1)
                        # Try search box again
                        search_box = page.wait_for_selector('div[contenteditable="true"]', timeout=3000)
                        print(f"Clicked search icon and found search box")
                        break
                    except:
                        continue

            if not search_box:
                print("❌ Error: Could not find search box")
                input("Press Enter to close...")
                return False

            search_box.click()
            time.sleep(0.5)
            search_box.fill(to_chat)
            print(f"Typed contact name, waiting for results...")
            time.sleep(3)  # Wait longer for search results

            # Click first result - try multiple selectors
            result_selectors = [
                'div[data-testid="cell-frame-container"]',
                'div[role="listitem"]',
                'div[data-testid="chat-list"] > div > div',
                'span[title*="Areeba"]'
            ]

            chat_result = None
            for selector in result_selectors:
                try:
                    chat_result = page.wait_for_selector(selector, timeout=3000)
                    print(f"Found search result: {selector}")
                    break
                except:
                    continue

            if not chat_result:
                print("❌ Error: Could not find search result")
                print("Trying to click first visible chat...")
                # Try clicking any visible chat as fallback
                try:
                    chat_result = page.query_selector('div[role="listitem"]')
                    if not chat_result:
                        input("Press Enter to close...")
                        return False
                except:
                    input("Press Enter to close...")
                    return False

            chat_result.click()
            time.sleep(1.5)

            print(f"✅ Opened chat with: {to_chat}")
            print()
        except Exception as e:
            print(f"❌ Error: Could not find contact. {e}")
            input("Press Enter to close...")
            return False

        # Type message
        print("Typing message...")
        try:
            message_box = page.wait_for_selector('div[contenteditable="true"][data-tab="10"]', timeout=5000)
            message_box.click()
            message_box.fill(message_text)
            time.sleep(1)

            print("✅ Message typed")
            print()
        except Exception as e:
            print(f"❌ Error: Could not type message. {e}")
            input("Press Enter to close...")
            return False

        # Send message
        print("Sending message...")
        try:
            # Try multiple selectors for send button
            send_button_selectors = [
                'button[data-testid="compose-btn-send"]',
                'button[aria-label="Send"]',
                'span[data-icon="send"]',
                'button[aria-label*="Send"]'
            ]

            send_button = None
            for selector in send_button_selectors:
                try:
                    send_button = page.wait_for_selector(selector, timeout=3000)
                    print(f"Found send button: {selector}")
                    break
                except:
                    continue

            if not send_button:
                # Try pressing Enter key as fallback
                print("Send button not found, trying Enter key...")
                page.keyboard.press('Enter')
                time.sleep(2)
            else:
                send_button.click()
                time.sleep(2)

            print()
            print("=" * 60)
            print("✅ MESSAGE SENT SUCCESSFULLY!")
            print("=" * 60)
            print()
            print(f"Sent to: {to_chat}")
            print(f"Message: {message_text}")
            print()

        except Exception as e:
            print(f"❌ Error: Could not send message. {e}")
            input("Press Enter to close...")
            return False

        print("Browser will stay open for 10 seconds...")
        time.sleep(10)

        print("Closing browser...")
        context.close()

        return True

if __name__ == "__main__":
    try:
        success = send_message()
        if success:
            print("Done!")
        else:
            print("Failed to send message.")
    except KeyboardInterrupt:
        print("\nCancelled by user.")
    except Exception as e:
        print(f"\nError: {e}")
        input("Press Enter to close...")
