import { chromium } from 'playwright';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const SESSION_DIR = path.join(__dirname, '../../secure/linkedin_session');

const postContent = `AI is transforming finance faster than most people realize.

Last year, financial institutions spent $35B on AI. But here's what's interesting: it's not just about algorithmic trading anymore.

The real revolution is happening in three areas:

**Risk Assessment**: AI models now predict credit risk with 40% more accuracy than traditional methods. They analyze thousands of data points in seconds—income, spending patterns, even social behavior.

**Fraud Detection**: Real-time AI catches suspicious transactions before they complete. Banks are stopping fraud attempts that would have slipped through rule-based systems.

**Personalized Banking**: AI advisors are making wealth management accessible to everyone, not just high-net-worth clients. Robo-advisors now manage over $1 trillion globally.

The challenge? Trust. People want AI to handle their money, but they need to understand how decisions are made. The winners will be institutions that balance automation with transparency.

If you're in fintech or banking, the question isn't whether to adopt AI—it's how fast you can implement it responsibly.

What's your take? Is AI making finance more accessible or more complex?

#AI #Finance #Fintech #Banking #Innovation`;

console.log('='.repeat(60));
console.log('LinkedIn AI in Finance Post - Live Browser Test');
console.log('='.repeat(60));
console.log(`\nPost length: ${postContent.length} characters`);
console.log('\n🚀 LIVE MODE - Launching browser...\n');

(async () => {
    try {
        console.log('[1/7] Launching Chrome browser...');
        const browser = await chromium.launch({
            headless: false,
            channel: 'chrome',
        });

        console.log('[2/7] Creating browser context...');
        const contextPath = path.join(SESSION_DIR, 'context');
        let context;
        
        try {
            if (fs.existsSync(path.join(contextPath, 'state.json'))) {
                context = await browser.newContext({
                    storageState: path.join(contextPath, 'state.json'),
                    viewport: { width: 1280, height: 720 },
                });
                console.log('    ✓ Loaded saved session');
            } else {
                context = await browser.newContext({
                    viewport: { width: 1280, height: 720 },
                });
                console.log('    ⚠ No saved session found');
            }
        } catch (error) {
            context = await browser.newContext({
                viewport: { width: 1280, height: 720 },
            });
            console.log('    ⚠ Could not load session');
        }

        const page = await context.newPage();

        console.log('[3/7] Navigating to LinkedIn feed...');
        await page.goto('https://www.linkedin.com/feed/', {
            waitUntil: 'domcontentloaded',
            timeout: 30000,
        });
        await page.waitForTimeout(2000);

        console.log('[4/7] Checking login status...');
        const currentUrl = page.url();
        if (currentUrl.includes('/login') || currentUrl.includes('/uas/login')) {
            console.log('    ✗ NOT LOGGED IN');
            await browser.close();
            process.exit(1);
        }
        console.log('    ✓ Logged in successfully');

        console.log('[5/7] Opening post composer...');
        const postButtonSelectors = [
            'button[aria-label*="Start a post"]',
            'button:has-text("Start a post")',
            '.share-box-feed-entry__trigger',
        ];

        let postButton = null;
        for (const selector of postButtonSelectors) {
            try {
                postButton = await page.waitForSelector(selector, { timeout: 3000 });
                if (postButton) {
                    console.log(`    ✓ Found post button: ${selector}`);
                    break;
                }
            } catch {
                continue;
            }
        }

        if (!postButton) {
            console.log('    ✗ Could not find post button');
            await browser.close();
            process.exit(1);
        }

        await postButton.click();
        await page.waitForTimeout(1500);

        console.log('[6/7] Filling post content...');
        const editorSelectors = [
            '.ql-editor[contenteditable="true"]',
            '[role="textbox"][contenteditable="true"]',
            '.share-creation-state__text-editor',
        ];

        let editor = null;
        for (const selector of editorSelectors) {
            try {
                editor = await page.waitForSelector(selector, { timeout: 3000 });
                if (editor) {
                    console.log(`    ✓ Found editor: ${selector}`);
                    break;
                }
            } catch {
                continue;
            }
        }

        if (!editor) {
            console.log('    ✗ Could not find post editor');
            await browser.close();
            process.exit(1);
        }

        await editor.click();
        await page.keyboard.type(postContent, { delay: 30 });
        console.log('    ✓ Post content filled (1,300+ characters)');

        if (!fs.existsSync(contextPath)) {
            fs.mkdirSync(contextPath, { recursive: true });
        }
        await context.storageState({
            path: path.join(contextPath, 'state.json'),
        });

        console.log('[7/7] Draft ready!');
        console.log('\n' + '='.repeat(60));
        console.log('✓ SUCCESS - AI in Finance post drafted');
        console.log('='.repeat(60));
        console.log('\n📋 Next steps:');
        console.log('  1. Review the post in the browser window');
        console.log('  2. Click the "Post" button to publish');
        console.log('  3. Or close the dialog to cancel');
        console.log('\n⚠️  Browser will stay open for manual review');
        console.log('    Press Ctrl+C in terminal when done\n');

    } catch (error) {
        console.error('\n✗ ERROR:', error.message);
        process.exit(1);
    }
})();
