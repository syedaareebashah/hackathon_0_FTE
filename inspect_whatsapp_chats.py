# WhatsApp Chat Inspector - Find correct selectors for chats
from playwright.sync_api import sync_playwright
import time

print("Starting WhatsApp Chat Inspector...")
print("This will help us find the correct selectors for individual chats\n")

with sync_playwright() as p:
    # Use saved session
    context = p.chromium.launch_persistent_context(
        user_data_dir='./secure/whatsapp_session',
        headless=False
    )

    page = context.pages[0] if context.pages else context.new_page()

    print("Navigating to WhatsApp Web...")
    page.goto("https://web.whatsapp.com")

    print("Waiting 15 seconds for WhatsApp to load...")
    time.sleep(15)

    print("\n" + "="*60)
    print("INSPECTING CHAT LIST")
    print("="*60)

    # Find the chat list container
    print("\n1. Looking for chat list container...")
    pane_side = page.query_selector('#pane-side')
    if pane_side:
        print("✓ Found #pane-side")
    else:
        print("✗ #pane-side not found")

    # Try to find individual chats
    print("\n2. Looking for individual chat elements...")

    chat_selectors = [
        ('div[data-testid="cell-frame-container"]', 'data-testid chat container'),
        ('div[role="listitem"]', 'role=listitem'),
        ('#pane-side > div > div > div', 'Direct children of pane-side'),
        ('div._ak8l', 'Class _ak8l (common WhatsApp class)'),
        ('div[tabindex="-1"]', 'tabindex=-1'),
    ]

    for selector, description in chat_selectors:
        try:
            chats = page.query_selector_all(selector)
            if chats:
                print(f"✓ Found {len(chats)} elements: {description} ({selector})")
            else:
                print(f"✗ Not found: {description} ({selector})")
        except Exception as e:
            print(f"✗ Error: {description} - {e}")

    # Try to find unread indicators
    print("\n3. Looking for unread message indicators...")

    unread_selectors = [
        ('span[data-testid="icon-unread-count"]', 'data-testid unread count'),
        ('span[aria-label*="unread"]', 'aria-label with unread'),
        ('div[aria-label*="unread"]', 'div aria-label with unread'),
        ('span._ao3e', 'Class _ao3e (unread badge)'),
    ]

    for selector, description in unread_selectors:
        try:
            elements = page.query_selector_all(selector)
            if elements:
                print(f"✓ Found {len(elements)} elements: {description} ({selector})")
            else:
                print(f"✗ Not found: {description} ({selector})")
        except Exception as e:
            print(f"✗ Error: {description} - {e}")

    # Get actual HTML structure of first few chats
    print("\n4. Getting HTML structure of chat list...")
    html_sample = page.evaluate("""() => {
        const paneS ide = document.querySelector('#pane-side');
        if (!paneSide) return 'pane-side not found';

        // Get first 3 direct children
        const children = Array.from(paneSide.children).slice(0, 3);
        return children.map(child => {
            return {
                tag: child.tagName,
                classes: child.className.substring(0, 50),
                id: child.id,
                children: child.children.length
            };
        });
    }""")

    print("Structure:", html_sample)

    print("\n" + "="*60)
    print("INSPECTION COMPLETE")
    print("="*60)
    print("\nPress Enter to close...")
    input()
    context.close()
