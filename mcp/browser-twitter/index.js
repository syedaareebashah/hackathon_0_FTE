#!/usr/bin/env node
/**
 * Twitter/X Browser MCP Server
 * Provides browser automation for Twitter/X posting via MCP protocol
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
const SESSION_DIR = path.join(__dirname, '../../secure/twitter_session');
const DRY_RUN = process.env.DRY_RUN !== 'false';
const MAX_TWEET_LENGTH = 280;

// Ensure session directory exists
if (!fs.existsSync(SESSION_DIR)) {
  fs.mkdirSync(SESSION_DIR, { recursive: true });
}

// Tool input schemas
const DraftTwitterPostSchema = z.object({
  text: z.string().min(1).max(280).describe('Tweet content (280 character limit)'),
  dry_run: z.boolean().optional().default(true).describe('If true, only preview without posting'),
});

class TwitterMCPServer {
  constructor() {
    this.server = new Server(
      {
        name: 'browser-twitter',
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
          name: 'draft_twitter_post',
          description: 'Draft or post a tweet to Twitter/X. Requires active Twitter session. 280 character limit.',
          inputSchema: {
            type: 'object',
            properties: {
              text: {
                type: 'string',
                description: 'Tweet content (280 character limit)',
                minLength: 1,
                maxLength: 280,
              },
              dry_run: {
                type: 'boolean',
                description: 'If true, only preview without posting (default: true)',
                default: true,
              },
            },
            required: ['text'],
          },
        },
      ],
    }));

    // Handle tool calls
    this.server.setRequestHandler(CallToolRequestSchema, async (request) => {
      if (request.params.name === 'draft_twitter_post') {
        return await this.handleDraftPost(request.params.arguments);
      }

      throw new Error(`Unknown tool: ${request.params.name}`);
    });
  }

  async initBrowser() {
    if (this.browser) return;

    console.error('[Twitter MCP] Initializing browser...');

    this.browser = await chromium.launch({
      headless: false,
      channel: 'chrome',
    });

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
      console.error('[Twitter MCP] Failed to load session, creating new context');
      this.context = await this.browser.newContext({
        viewport: { width: 1280, height: 720 },
        userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
      });
    }

    this.page = await this.context.newPage();
  }

  async checkLoginStatus() {
    console.error('[Twitter MCP] Checking login status...');

    await this.page.goto('https://twitter.com/home', {
      waitUntil: 'domcontentloaded',
      timeout: 30000,
    });

    await this.page.waitForTimeout(2000);

    const currentUrl = this.page.url();

    if (currentUrl.includes('/login') || currentUrl.includes('/i/flow/login')) {
      return false;
    }

    try {
      await this.page.waitForSelector('[data-testid="SideNav_NewTweet_Button"]', { timeout: 5000 });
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

    console.error('[Twitter MCP] Session saved');
  }

  async handleDraftPost(args) {
    try {
      const input = DraftTwitterPostSchema.parse(args);
      const isDryRun = input.dry_run ?? DRY_RUN;

      console.error(`[Twitter MCP] Draft post request (dry_run: ${isDryRun})`);
      console.error(`[Twitter MCP] Tweet length: ${input.text.length}/${MAX_TWEET_LENGTH} characters`);

      // Validate length
      if (input.text.length > MAX_TWEET_LENGTH) {
        return {
          content: [
            {
              type: 'text',
              text: JSON.stringify({
                success: false,
                error: `Tweet exceeds ${MAX_TWEET_LENGTH} character limit`,
                character_count: input.text.length,
                max_length: MAX_TWEET_LENGTH,
              }, null, 2),
            },
          ],
          isError: true,
        };
      }

      // DRY_RUN mode
      if (isDryRun) {
        console.error('[Twitter MCP] DRY_RUN mode - no actual posting');
        console.error('--- TWEET CONTENT ---');
        console.error(input.text);
        console.error('--- END CONTENT ---');

        return {
          content: [
            {
              type: 'text',
              text: JSON.stringify({
                success: true,
                dry_run: true,
                message: 'DRY_RUN: Tweet validated. Set dry_run=false to actually post.',
                tweet_preview: input.text,
                character_count: input.text.length,
                remaining_chars: MAX_TWEET_LENGTH - input.text.length,
              }, null, 2),
            },
          ],
        };
      }

      // Initialize browser
      await this.initBrowser();

      // Check login
      const isLoggedIn = await this.checkLoginStatus();

      if (!isLoggedIn) {
        return {
          content: [
            {
              type: 'text',
              text: JSON.stringify({
                success: false,
                error: 'not_logged_in',
                message: 'Twitter session expired. Please log in manually in the browser.',
              }, null, 2),
            },
          ],
        };
      }

      // Navigate to compose
      console.error('[Twitter MCP] Opening tweet composer...');
      await this.page.goto('https://twitter.com/compose/tweet', {
        waitUntil: 'domcontentloaded',
      });

      await this.page.waitForTimeout(2000);

      // Find text area
      const textArea = await this.page.waitForSelector('[data-testid="tweetTextarea_0"]', { timeout: 5000 });

      if (!textArea) {
        throw new Error('Could not find tweet text area');
      }

      // Fill tweet
      await textArea.click();
      await this.page.keyboard.type(input.text, { delay: 10 });

      console.error('[Twitter MCP] Tweet content filled');
      console.error('[Twitter MCP] Draft ready - PAUSED for manual review');
      console.error('[Twitter MCP] To post: Click the "Post" button in the browser');

      // Save session
      await this.saveSession();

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
              remaining_chars: MAX_TWEET_LENGTH - input.text.length,
              next_steps: [
                'Review the tweet in the browser window',
                'Click "Post" button to publish',
                'Or close the dialog to cancel',
              ],
            }, null, 2),
          },
        ],
      };

    } catch (error) {
      console.error('[Twitter MCP] Error:', error.message);

      return {
        content: [
          {
            type: 'text',
            text: JSON.stringify({
              success: false,
              error: error.message,
              message: 'Failed to draft Twitter post',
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
    console.error('[Twitter MCP] Server running on stdio');
  }
}

// Start server
const server = new TwitterMCPServer();

process.on('SIGINT', async () => {
  console.error('[Twitter MCP] Shutting down...');
  await server.cleanup();
  process.exit(0);
});

server.run().catch((error) => {
  console.error('[Twitter MCP] Fatal error:', error);
  process.exit(1);
});
