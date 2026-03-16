"""
WhatsApp Debug Script - Captures HTML structure to diagnose selector issues
"""
import os
from playwright.sync_api import sync_playwright

SESSION_DIR = 'secure/whatsapp_session'

def main():
    print("Starting WhatsApp Debug...")

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,
            channel='chrome'
        )

        context_path = os.path.join(SESSION_DIR, 'context')

        if os.path.exists(os.path.join(context_path, 'state.json')):
            context = browser.new_context(
                storage_state=os.path.join(context_path, 'state.json'),
                viewport={'width': 1280, 'height': 720}
            )
            print("Loaded saved session")
        else:
            print("ERROR: No saved session found. Run whatsapp_watcher.py first.")
            browser.close()
            return

        page = context.new_page()
        page.goto('https://web.whatsapp.com')

        print("Waiting for WhatsApp to load...")
        try:
            page.wait_for_selector('#pane-side', timeout=30000)
            print("WhatsApp loaded!")
        except:
            print("Could not detect WhatsApp load")

        input("\nPress Enter after you have an UNREAD message visible in the chat list...")

        # Take screenshot
        page.screenshot(path='debug_screenshot.png')
        print("Screenshot saved: debug_screenshot.png")

        # Try different selectors
        print("\n=== Testing Selectors ===")

        # Test 1: Cell frame containers
        containers = page.query_selector_all('[data-testid="cell-frame-container"]')
        print(f"[data-testid='cell-frame-container']: {len(containers)} found")

        # Test 2: Unread badges
        badges = page.query_selector_all('[data-testid="icon-unread-count"]')
        print(f"[data-testid='icon-unread-count']: {len(badges)} found")

        # Test 3: Alternative unread indicators
        alt_badges = page.query_selector_all('[aria-label*="unread"]')
        print(f"[aria-label*='unread']: {len(alt_badges)} found")

        # Test 4: Span with unread count
        span_badges = page.query_selector_all('span[data-icon="unread-count"]')
        print(f"span[data-icon='unread-count']: {len(span_badges)} found")

        # Test 5: Any element with "unread" in class
        unread_class = page.query_selector_all('[class*="unread"]')
        print(f"[class*='unread']: {len(unread_class)} found")

        print("\n=== Analyzing First 5 Chats ===")
        for i, container in enumerate(containers[:5]):
            print(f"\nChat {i+1}:")

            # Get chat name
            name_elem = container.query_selector('[data-testid="cell-frame-title"]')
            name = name_elem.inner_text() if name_elem else "No name"
            print(f"  Name: {name}")

            # Get message text
            msg_elem = container.query_selector('[data-testid="last-msg-text"]')
            msg = msg_elem.inner_text() if msg_elem else "No message"
            print(f"  Message: {msg[:50]}")

            # Check for unread badge
            badge = container.query_selector('[data-testid="icon-unread-count"]')
            print(f"  Has unread badge: {badge is not None}")

            # Check for alternative unread indicators
            alt_badge = container.query_selector('span[data-icon="unread-count"]')
            print(f"  Has alt badge: {alt_badge is not None}")

            # Get HTML snippet
            html = container.inner_html()
            if 'unread' in html.lower():
                print(f"  Contains 'unread' in HTML: YES")
            else:
                print(f"  Contains 'unread' in HTML: NO")

        print("\n=== Saving HTML Dump ===")
        html_content = page.content()
        with open('debug_whatsapp.html', 'w', encoding='utf-8') as f:
            f.write(html_content)
        print("HTML saved: debug_whatsapp.html")

        input("\nPress Enter to close...")
        browser.close()

if __name__ == "__main__":
    main()
