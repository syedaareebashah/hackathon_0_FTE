#!/usr/bin/env node
/**
 * LinkedIn Browser MCP Server
 * Provides browser automation for LinkedIn posting via MCP protocol
 */

import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from '@modelcontextprotocol/sdk/types.js';
import { chromium } from 'playwright';
import { z } from 'zod';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Configuration
const SESSION_DIR = path.join(__dirname, '../../secure/linkedin_session');
const DRY_RUN = process.env.DRY_RUN !== 'false'; // Default to true for safety

// Ensure session directory exists
if (!fs.existsSync(SESSION_DIR)) {
  fs.mkdirSync(SESSION_DIR, { recursive: true });
}

// Tool input schemas
const DraftLinkedInPostSchema = z.object({
  text: z.string().min(100).max(3000).describe('Post content (100-3000 characters)'),
  dry_run: z.boolean().optional().default(true).describe('If true, only preview without posting'),
  schedule_time: z.string().optional().describe('ISO timestamp for scheduled posting (not implemented yet)'),
});

class LinkedInMCPServer {
  constructor() {
    this.server = new Server(
      {
        name: 'browser-linkedin',
        version: '1.0.0',
      },
      {
        capabilities: {
          tools: {},
        },
      }
    );

    this.browser = null;
    this.context = null;
    this.page = null;

    this.setupHandlers();
  }

  setupHandlers() {
    // List available tools
    this.server.setRequestHandler(ListToolsRequestSchema, async () => ({
      tools: [
        {
          name: 'draft_linkedin_post',
          description: 'Draft or post content to LinkedIn. Requires active LinkedIn session.',
          inputSchema: {
            type: 'object',
            properties: {
              text: {
                type: 'string',
                description: 'Post content (100-3000 characters)',
                minLength: 100,
                maxLength: 3000,
              },
              dry_run: {
                type: 'boolean',
                description: 'If true, only preview without posting (default: true)',
                default: true,
              },
              schedule_time: {
                type: 'string',
                description: 'ISO timestamp for scheduled posting (not implemented yet)',
              },
            },
            required: ['text'],
          },
        },
      ],
    }));

    // Handle tool calls
    this.server.setRequestHandler(CallToolRequestSchema, async (request) => {
      if (request.params.name === 'draft_linkedin_post') {
        return await this.handleDraftPost(request.params.arguments);
      }

      throw new Error(`Unknown tool: ${request.params.name}`);
    });
  }

  async initBrowser() {
    if (this.browser) return;

    console.error('[LinkedIn MCP] Initializing browser...');

    this.browser = await chromium.launch({
      headless: false, // Show browser for manual login if needed
      channel: 'chrome', // Use Chrome if available
    });

    // Load persistent context (preserves login session)
    const contextPath = path.join(SESSION_DIR, 'context');

    try {
      this.context = await this.browser.newContext({
        storageState: fs.existsSync(path.join(contextPath, 'state.json'))
          ? path.join(contextPath, 'state.json')
          : undefined,
        viewport: { width: 1280, height: 720 },
        userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
      });
    } catch (error) {
      console.error('[LinkedIn MCP] Failed to load session, creating new context');
      this.context = await this.browser.newContext({
        viewport: { width: 1280, height: 720 },
        userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
      });
    }

    this.page = await this.context.newPage();
  }

  async checkLoginStatus() {
    console.error('[LinkedIn MCP] Checking login status...');

    await this.page.goto('https://www.linkedin.com/feed/', {
      waitUntil: 'domcontentloaded',
      timeout: 30000,
    });

    // Wait a bit for redirects
    await this.page.waitForTimeout(2000);

    const currentUrl = this.page.url();

    // If redirected to login page, user is not logged in
    if (currentUrl.includes('/login') || currentUrl.includes('/uas/login')) {
      return false;
    }

    // Check for feed elements to confirm we're logged in
    try {
      await this.page.waitForSelector('[data-test-id="feed-container"]', { timeout: 5000 });
      return true;
    } catch {
      return false;
    }
  }

  async saveSession() {
    const contextPath = path.join(SESSION_DIR, 'context');
    if (!fs.existsSync(contextPath)) {
      fs.mkdirSync(contextPath, { recursive: true });
    }

    await this.context.storageState({
      path: path.join(contextPath, 'state.json'),
    });

    console.error('[LinkedIn MCP] Session saved');
  }

  async handleDraftPost(args) {
    try {
      // Validate input
      const input = DraftLinkedInPostSchema.parse(args);
      const isDryRun = input.dry_run ?? DRY_RUN;

      console.error(`[LinkedIn MCP] Draft post request (dry_run: ${isDryRun})`);
      console.error(`[LinkedIn MCP] Post length: ${input.text.length} characters`);

      // DRY_RUN mode - just log and return
      if (isDryRun) {
        console.error('[LinkedIn MCP] DRY_RUN mode - no actual posting');
        console.error('--- POST CONTENT ---');
        console.error(input.text);
        console.error('--- END CONTENT ---');

        return {
          content: [
            {
              type: 'text',
              text: JSON.stringify({
                success: true,
                dry_run: true,
                message: 'DRY_RUN: Post content validated. Set dry_run=false to actually post.',
                post_preview: input.text.substring(0, 100) + '...',
                character_count: input.text.length,
              }, null, 2),
            },
          ],
        };
      }

      // Initialize browser if needed
      await this.initBrowser();

      // Check login status
      const isLoggedIn = await this.checkLoginStatus();

      if (!isLoggedIn) {
        return {
          content: [
            {
              type: 'text',
              text: JSON.stringify({
                success: false,
                error: 'not_logged_in',
                message: 'LinkedIn session expired. Run: node mcp/browser-linkedin/login.js',
              }, null, 2),
            },
          ],
        };
      }

      // Navigate to feed
      await this.page.goto('https://www.linkedin.com/feed/', {
        waitUntil: 'domcontentloaded',
      });

      // Click "Start a post" button
      console.error('[LinkedIn MCP] Opening post composer...');

      // Try multiple selectors for the post button
      const postButtonSelectors = [
        'button[aria-label*="Start a post"]',
        'button:has-text("Start a post")',
        '.share-box-feed-entry__trigger',
      ];

      let postButton = null;
      for (const selector of postButtonSelectors) {
        try {
          postButton = await this.page.waitForSelector(selector, { timeout: 3000 });
          if (postButton) break;
        } catch {
          continue;
        }
      }

      if (!postButton) {
        throw new Error('Could not find post button');
      }

      await postButton.click();

      // Wait for post editor to appear
      await this.page.waitForTimeout(1000);

      // Find the text editor
      console.error('[LinkedIn MCP] Filling post content...');

      const editorSelectors = [
        '.ql-editor[contenteditable="true"]',
        '[role="textbox"][contenteditable="true"]',
        '.share-creation-state__text-editor',
      ];

      let editor = null;
      for (const selector of editorSelectors) {
        try {
          editor = await this.page.waitForSelector(selector, { timeout: 3000 });
          if (editor) break;
        } catch {
          continue;
        }
      }

      if (!editor) {
        throw new Error('Could not find post editor');
      }

      // Fill in the post content
      await editor.click();
      await this.page.keyboard.type(input.text, { delay: 10 });

      console.error('[LinkedIn MCP] Post content filled');
      console.error('[LinkedIn MCP] Draft ready - PAUSED for manual review');
      console.error('[LinkedIn MCP] To post: Click the "Post" button in the browser');
      console.error('[LinkedIn MCP] To cancel: Close the post dialog');

      // Save session
      await this.saveSession();

      // Return success (draft created, not posted)
      return {
        content: [
          {
            type: 'text',
            text: JSON.stringify({
              success: true,
              draft_created: true,
              posted: false,
              message: 'Draft created successfully. Manual review required - click Post button in browser to publish.',
              character_count: input.text.length,
              next_steps: [
                'Review the post in the browser window',
                'Click "Post" button to publish',
                'Or close the dialog to cancel',
              ],
            }, null, 2),
          },
        ],
      };

    } catch (error) {
      console.error('[LinkedIn MCP] Error:', error.message);

      return {
        content: [
          {
            type: 'text',
            text: JSON.stringify({
              success: false,
              error: error.message,
              message: 'Failed to draft LinkedIn post',
            }, null, 2),
          },
        ],
        isError: true,
      };
    }
  }

  async cleanup() {
    if (this.browser) {
      await this.browser.close();
    }
  }

  async run() {
    const transport = new StdioServerTransport();
    await this.server.connect(transport);
    console.error('[LinkedIn MCP] Server running on stdio');
  }
}

// Start server
const server = new LinkedInMCPServer();

process.on('SIGINT', async () => {
  console.error('[LinkedIn MCP] Shutting down...');
  await server.cleanup();
  process.exit(0);
});

server.run().catch((error) => {
  console.error('[LinkedIn MCP] Fatal error:', error);
  process.exit(1);
});
