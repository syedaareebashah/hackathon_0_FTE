#!/usr/bin/env node
/**
 * LinkedIn Login Helper
 * Opens a browser window for manual LinkedIn login and saves the session
 */

import { chromium } from 'playwright';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const SESSION_DIR = path.join(__dirname, '../../secure/linkedin_session');
const CONTEXT_PATH = path.join(SESSION_DIR, 'context');

async function login() {
  console.log('LinkedIn Login Helper');
  console.log('====================\n');

  // Ensure directories exist
  if (!fs.existsSync(CONTEXT_PATH)) {
    fs.mkdirSync(CONTEXT_PATH, { recursive: true });
  }

  console.log('Launching browser...');

  const browser = await chromium.launch({
    headless: false,
    channel: 'chrome',
  });

  const context = await browser.newContext({
    viewport: { width: 1280, height: 720 },
    userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
  });

  const page = await context.newPage();

  console.log('Opening LinkedIn login page...');
  await page.goto('https://www.linkedin.com/login');

  console.log('\n=== INSTRUCTIONS ===');
  console.log('1. Log in to LinkedIn in the browser window');
  console.log('2. Complete any 2FA/verification if prompted');
  console.log('3. Wait until you see your LinkedIn feed');
  console.log('4. Press ENTER in this terminal to save the session\n');

  // Wait for user to press Enter
  await new Promise((resolve) => {
    process.stdin.once('data', resolve);
  });

  console.log('Verifying login...');

  // Check if we're on the feed page
  const currentUrl = page.url();
  if (currentUrl.includes('/feed') || currentUrl.includes('/mynetwork')) {
    console.log('✓ Login successful!');

    // Save session
    console.log('Saving session...');
    await context.storageState({
      path: path.join(CONTEXT_PATH, 'state.json'),
    });

    console.log('✓ Session saved to:', path.join(CONTEXT_PATH, 'state.json'));
    console.log('\nYou can now use the LinkedIn MCP server.');
  } else {
    console.log('✗ Login verification failed');
    console.log('Current URL:', currentUrl);
    console.log('Please make sure you are logged in and on the LinkedIn feed page.');
  }

  await browser.close();
  process.exit(0);
}

login().catch((error) => {
  console.error('Error:', error.message);
  process.exit(1);
});
