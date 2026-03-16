"""
WhatsApp Inspector - Detailed HTML analysis for unread messages
"""
import os
from playwright.sync_api import sync_playwright

SESSION_DIR = 'secure/whatsapp_session'

def main():
    print("Starting WhatsApp Inspector...")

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

        # Get all chat elements
        all_chats = page.query_selector_all('#pane-side > div > div > div')
        print(f"\nFound {len(all_chats)} chat elements")

        # Find first unread chat
        for i, chat in enumerate(all_chats[:10]):
            unread_indicator = chat.query_selector('[aria-label*="unread"]')
            if unread_indicator:
                print(f"\n{'='*60}")
                print(f"UNREAD CHAT #{i+1}")
                print(f"{'='*60}")

                # Get full HTML
                html = chat.inner_html()

                # Save to file
                with open(f'debug_chat_{i+1}.html', 'w', encoding='utf-8') as f:
                    f.write(html)
                print(f"Saved HTML to: debug_chat_{i+1}.html")

                # Get all text content
                all_text = chat.inner_text()
                print(f"\nAll text content:\n{all_text}")
                print(f"\n{'-'*60}")

                # Analyze all spans
                spans = chat.query_selector_all('span')
                print(f"\nFound {len(spans)} span elements:")
                for j, span in enumerate(spans):
                    text = span.inner_text().strip()
                    if text:
                        # Get attributes
                        attrs = []
                        for attr in ['data-testid', 'title', 'aria-label', 'class', 'dir']:
                            val = span.get_attribute(attr)
                            if val:
                                attrs.append(f"{attr}='{val}'")

                        attr_str = " ".join(attrs) if attrs else "no attributes"
                        print(f"  [{j+1}] '{text[:50]}' ({attr_str})")

                break

        input("\nPress Enter to close...")
        browser.close()

if __name__ == "__main__":
    main()
