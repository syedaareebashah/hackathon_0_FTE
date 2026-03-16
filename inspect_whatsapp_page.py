# WhatsApp Web Page Inspector
# This will show us what's actually on the page after login

from playwright.sync_api import sync_playwright
import time

print("Starting WhatsApp Web Page Inspector...")
print("This will help us see what's actually on the page\n")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()

    print("Navigating to WhatsApp Web...")
    page.goto("https://web.whatsapp.com")

    print("\n" + "="*60)
    print("PLEASE SCAN THE QR CODE NOW")
    print("You have 60 seconds...")
    print("="*60 + "\n")

    # Wait longer for QR scan
    time.sleep(60)

    print("Taking screenshot...")
    page.screenshot(path="whatsapp_debug.png")
    print("✓ Screenshot saved to: whatsapp_debug.png")

    print("\nChecking page title...")
    title = page.title()
    print(f"Page title: {title}")

    print("\nChecking page URL...")
    url = page.url
    print(f"Current URL: {url}")

    print("\nLooking for any elements with 'chat' in their attributes...")
    # Get all elements and check their attributes
    elements_info = page.evaluate("""() => {
        const elements = document.querySelectorAll('*');
        const results = [];

        elements.forEach(el => {
            // Check for data-testid attributes
            const testId = el.getAttribute('data-testid');
            if (testId && testId.includes('chat')) {
                results.push(`data-testid="${testId}"`);
            }

            // Check for id attributes
            const id = el.getAttribute('id');
            if (id && (id.includes('chat') || id.includes('pane') || id.includes('side'))) {
                results.push(`id="${id}"`);
            }

            // Check for class names
            const className = el.className;
            if (typeof className === 'string' && (className.includes('chat') || className.includes('pane'))) {
                results.push(`class="${className.substring(0, 50)}"`);
            }
        });

        return [...new Set(results)].slice(0, 20); // Return unique, first 20
    }""")

    if elements_info:
        print("\nFound elements with 'chat' or 'pane' in attributes:")
        for info in elements_info:
            print(f"  - {info}")
    else:
        print("\n✗ No elements found with 'chat' or 'pane' keywords")

    print("\nChecking for common WhatsApp Web elements...")
    common_selectors = [
        ('div[role="application"]', 'Main app container'),
        ('div[role="textbox"]', 'Message input box'),
        ('header', 'Header element'),
        ('canvas', 'QR code canvas'),
        ('div[data-testid]', 'Any element with data-testid'),
    ]

    for selector, description in common_selectors:
        try:
            element = page.query_selector(selector)
            if element:
                print(f"  ✓ Found: {description} ({selector})")
            else:
                print(f"  ✗ Not found: {description} ({selector})")
        except Exception as e:
            print(f"  ✗ Error checking {description}: {e}")

    print("\n" + "="*60)
    print("DIAGNOSIS COMPLETE")
    print("="*60)
    print("\nPlease check:")
    print("1. whatsapp_debug.png - to see what's on the page")
    print("2. The elements listed above - to find working selectors")
    print("\nPress Enter to close...")
    input()
    browser.close()
