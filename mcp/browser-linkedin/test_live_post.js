import { chromium } from 'playwright';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const SESSION_DIR = path.join(__dirname, '../../secure/linkedin_session');
const DRY_RUN = process.env.DRY_RUN !== 'false'; // Check environment variable

const postContent = `Testing live browser automation from my Personal AI Employee! This post is being drafted by Playwright right now. #AI #Automation #LiveTest`;

console.log('='.repeat(60));
console.log('LinkedIn Live Browser Test');
console.log('='.repeat(60));
console.log(`\nDRY_RUN: ${DRY_RUN}`);
console.log(`Post length: ${postContent.length} characters`);
console.log('\nPost content:');
console.log('-'.repeat(60));
console.log(postContent);
console.log('-'.repeat(60));

if (DRY_RUN) {
    console.log('\n✓ DRY_RUN mode - no browser action');
    console.log('Set DRY_RUN=false to enable live posting');
    process.exit(0);
}

console.log('\n🚀 LIVE MODE - Launching browser...\n');

(async () => {
    try {
        // Launch browser
        console.log('[1/7] Launching Chrome browser...');
        const browser = await chromium.launch({
            headless: false,
            channel: 'chrome',
        });

        // Create context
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
                console.log('    ⚠ No saved session found - may need to login');
            }
        } catch (error) {
            context = await browser.newContext({
                viewport: { width: 1280, height: 720 },
            });
            console.log('    ⚠ Could not load session - creating new context');
        }

        const page = await context.newPage();

        // Navigate to LinkedIn
        console.log('[3/7] Navigating to LinkedIn feed...');
        await page.goto('https://www.linkedin.com/feed/', {
            waitUntil: 'domcontentloaded',
            timeout: 30000,
        });
        await page.waitForTimeout(2000);

        // Check if logged in
        console.log('[4/7] Checking login status...');
        const currentUrl = page.url();
        if (currentUrl.includes('/login') || currentUrl.includes('/uas/login')) {
            console.log('    ✗ NOT LOGGED IN');
            console.log('    Please run: node login.js');
            await browser.close();
            process.exit(1);
        }
        console.log('    ✓ Logged in successfully');

        // Find and click post button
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

        // Fill post content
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
        await page.keyboard.type(postContent, { delay: 50 });
        console.log('    ✓ Post content filled');

        // Save session
        if (!fs.existsSync(contextPath)) {
            fs.mkdirSync(contextPath, { recursive: true });
        }
        await context.storageState({
            path: path.join(contextPath, 'state.json'),
        });

        console.log('[7/7] Draft ready!');
        console.log('\n' + '='.repeat(60));
        console.log('✓ SUCCESS - Post drafted in LinkedIn composer');
        console.log('='.repeat(60));
        console.log('\n📋 Next steps:');
        console.log('  1. Review the post in the browser window');
        console.log('  2. Click the "Post" button to publish');
        console.log('  3. Or close the dialog to cancel');
        console.log('\n⚠️  Browser will stay open for manual review');
        console.log('    Press Ctrl+C in terminal when done\n');

    } catch (error) {
        console.error('\n✗ ERROR:', error.message);
        console.error('\nFull error:', error);
        process.exit(1);
    }
})();
