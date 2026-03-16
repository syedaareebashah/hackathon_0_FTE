# WhatsApp Watcher - Quick Test Script
# Use this to verify WhatsApp Web selectors before running full watcher

from playwright.sync_api import sync_playwright
import time

print("Starting WhatsApp Web selector test...")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()

    print("Navigating to WhatsApp Web...")
    page.goto("https://web.whatsapp.com")

    print("\nWaiting 30 seconds for you to scan QR code...")
    print("Please scan the QR code now!")
    time.sleep(30)

    print("\nTesting selectors...")

    # Test various selectors
    selectors = [
        'div[data-testid="chat-list"]',
        '[data-testid="conversation-panel-wrapper"]',
        '[data-testid="chat"]',
        '#pane-side',
        '[data-testid="cell-frame-container"]'
    ]

    for selector in selectors:
        try:
            element = page.query_selector(selector)
            if element:
                print(f"✓ Found: {selector}")
            else:
                print(f"✗ Not found: {selector}")
        except Exception as e:
            print(f"✗ Error with {selector}: {e}")

    print("\nTest complete. Press Enter to close...")
    input()
    browser.close()
