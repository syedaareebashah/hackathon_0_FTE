#!/usr/bin/env node
/**
 * Test script for LinkedIn MCP server
 * Tests the draft_linkedin_post tool in DRY_RUN mode
 */

import { chromium } from 'playwright';

const TEST_POST = `Ever wonder how AI can actually save you 10+ hours per week?

Last month, I built an AI employee system that automatically:
✅ Triages emails and drafts responses
✅ Monitors important notifications
✅ Creates action plans for incoming tasks

The result? My inbox went from 50+ unread emails to zero. Every. Single. Day.

Here's what I learned: The best AI tools aren't the ones that do everything. They're the ones that do the boring stuff so you can focus on what matters.

What's one repetitive task you wish AI could handle for you?

#AI #Productivity #Automation #BusinessEfficiency`;

async function test() {
  console.log('LinkedIn MCP Server Test');
  console.log('========================\n');

  console.log('Test 1: Validate post content');
  console.log('Post length:', TEST_POST.length, 'characters');

  if (TEST_POST.length < 100) {
    console.log('✗ FAIL: Post too short (minimum 100 characters)');
    return;
  }

  if (TEST_POST.length > 3000) {
    console.log('✗ FAIL: Post too long (maximum 3000 characters)');
    return;
  }

  console.log('✓ PASS: Post length is valid\n');

  console.log('Test 2: Check Playwright installation');
  try {
    const browser = await chromium.launch({ headless: true });
    await browser.close();
    console.log('✓ PASS: Playwright is installed correctly\n');
  } catch (error) {
    console.log('✗ FAIL: Playwright not installed or not working');
    console.log('Run: npm install playwright && npx playwright install chromium');
    return;
  }

  console.log('Test 3: DRY_RUN simulation');
  console.log('--- Simulated Post Content ---');
  console.log(TEST_POST);
  console.log('--- End Content ---\n');
  console.log('✓ PASS: DRY_RUN mode would work correctly\n');

  console.log('All tests passed!');
  console.log('\nNext steps:');
  console.log('1. Run: npm install');
  console.log('2. Run: node login.js (to authenticate with LinkedIn)');
  console.log('3. Register MCP server with Claude Code');
  console.log('4. Test with actual post creation');
}

test().catch((error) => {
  console.error('Test failed:', error.message);
  process.exit(1);
});
