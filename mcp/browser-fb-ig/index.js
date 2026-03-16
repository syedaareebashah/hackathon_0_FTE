#!/usr/bin/env node
/**
 * Facebook & Instagram Browser MCP Server
 * Provides browser automation for Facebook and Instagram posting via MCP protocol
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
const SESSION_DIR = path.join(__dirname, '../../secure/fb_ig_session');
const DRY_RUN = process.env.DRY_RUN !== 'false';

// Ensure session directory exists
if (!fs.existsSync(SESSION_DIR)) {
  fs.mkdirSync(SESSION_DIR, { recursive: true });
}

// Tool input schemas
const DraftFacebookPostSchema = z.object({
  text: z.string().min(1).describe('Post content'),
  dry_run: z.boolean().optional().default(true).describe('If true, only preview without posting'),
});

const DraftInstagramPostSchema = z.object({
  caption: z.string().min(1).max(2200).describe('Post caption (2,200 character limit)'),
  image_path: z.string().optional().describe('Optional path to image file'),
  dry_run: z.boolean().optional().default(true).describe('If true, only preview without posting'),
});

class FacebookInstagramMCPServer {
  constructor() {
    this.server = new Server(
      {
        name: 'browser-fb-ig',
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
          name: 'draft_facebook_post',
          description: 'Draft or post content to Facebook. Requires active Facebook session.',
          inputSchema: {
            type: 'object',
            properties: {
              text: {
                type: 'string',
                description: 'Post content',
                minLength: 1,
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
        {
          name: 'draft_instagram_post',
          description: 'Draft or post content to Instagram with optional image. Requires active Instagram session.',
          inputSchema: {
            type: 'object',
            properties: {
              caption: {
                type: 'string',
                description: 'Post caption (2,200 character limit)',
                minLength: 1,
                maxLength: 2200,
              },
              image_path: {
                type: 'string',
                description: 'Optional path to image file',
              },
              dry_run: {
                type: 'boolean',
                description: 'If true, only preview without posting (default: true)',
                default: true,
              },
            },
            required: ['caption'],
          },
        },
      ],
    }));

    // Handle tool calls
    this.server.setRequestHandler(CallToolRequestSchema, async (request) => {
      if (request.params.name === 'draft_facebook_post') {
        return await this.handleFacebookPost(request.params.arguments);
      } else if (request.params.name === 'draft_instagram_post') {
        return await this.handleInstagramPost(request.params.arguments);
      }

      throw new Error(`Unknown tool: ${request.params.name}`);
    });
  }

  async initBrowser() {
    if (this.browser) return;

    console.error('[FB/IG MCP] Initializing browser...');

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
      console.error('[FB/IG MCP] Failed to load session, creating new context');
      this.context = await this.browser.newContext({
        viewport: { width: 1280, height: 720 },
        userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
      });
    }

    this.page = await this.context.newPage();
  }

  async saveSession() {
    const contextPath = path.join(SESSION_DIR, 'context');
    if (!fs.existsSync(contextPath)) {
      fs.mkdirSync(contextPath, { recursive: true });
    }

    await this.context.storageState({
      path: path.join(contextPath, 'state.json'),
    });

    console.error('[FB/IG MCP] Session saved');
  }

  async handleFacebookPost(args) {
    try {
      const input = DraftFacebookPostSchema.parse(args);
      const isDryRun = input.dry_run ?? DRY_RUN;

      console.error(`[Facebook MCP] Draft post request (dry_run: ${isDryRun})`);
      console.error(`[Facebook MCP] Post length: ${input.text.length} characters`);

      // DRY_RUN mode
      if (isDryRun) {
        console.error('[Facebook MCP] DRY_RUN mode - no actual posting');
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
                message: 'DRY_RUN: Post validated. Set dry_run=false to actually post.',
                post_preview: input.text.substring(0, 100) + (input.text.length > 100 ? '...' : ''),
                character_count: input.text.length,
              }, null, 2),
            },
          ],
        };
      }

      // Initialize browser
      await this.initBrowser();

      // Navigate to Facebook
      console.error('[Facebook MCP] Navigating to Facebook...');
      await this.page.goto('https://www.facebook.com', {
        waitUntil: 'domcontentloaded',
        timeout: 30000,
      });

      await this.page.waitForTimeout(2000);

      // Check if logged in
      const currentUrl = this.page.url();
      if (currentUrl.includes('/login')) {
        return {
          content: [
            {
              type: 'text',
              text: JSON.stringify({
                success: false,
                error: 'not_logged_in',
                message: 'Facebook session expired. Please log in manually in the browser.',
              }, null, 2),
            },
          ],
        };
      }

      // Click create post button
      console.error('[Facebook MCP] Opening post composer...');
      const createPostSelectors = [
        '[aria-label="Create a post"]',
        '[aria-label*="What\'s on your mind"]',
        'div[role="button"]:has-text("What\'s on your mind")',
      ];

      let createButton = null;
      for (const selector of createPostSelectors) {
        try {
          createButton = await this.page.waitForSelector(selector, { timeout: 3000 });
          if (createButton) break;
        } catch {
          continue;
        }
      }

      if (!createButton) {
        throw new Error('Could not find create post button');
      }

      await createButton.click();
      await this.page.waitForTimeout(2000);

      // Find text area
      const textAreaSelectors = [
        '[aria-label="What\'s on your mind?"]',
        '[contenteditable="true"][role="textbox"]',
        'div[contenteditable="true"]',
      ];

      let textArea = null;
      for (const selector of textAreaSelectors) {
        try {
          textArea = await this.page.waitForSelector(selector, { timeout: 3000 });
          if (textArea) break;
        } catch {
          continue;
        }
      }

      if (!textArea) {
        throw new Error('Could not find post text area');
      }

      // Fill post
      await textArea.click();
      await this.page.keyboard.type(input.text, { delay: 10 });

      console.error('[Facebook MCP] Post content filled');
      console.error('[Facebook MCP] Draft ready - PAUSED for manual review');
      console.error('[Facebook MCP] To post: Click the "Post" button in the browser');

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
      console.error('[Facebook MCP] Error:', error.message);

      return {
        content: [
          {
            type: 'text',
            text: JSON.stringify({
              success: false,
              error: error.message,
              message: 'Failed to draft Facebook post',
            }, null, 2),
          },
        ],
        isError: true,
      };
    }
  }

  async handleInstagramPost(args) {
    try {
      const input = DraftInstagramPostSchema.parse(args);
      const isDryRun = input.dry_run ?? DRY_RUN;

      console.error(`[Instagram MCP] Draft post request (dry_run: ${isDryRun})`);
      console.error(`[Instagram MCP] Caption length: ${input.caption.length} characters`);
      if (input.image_path) {
        console.error(`[Instagram MCP] Image: ${input.image_path}`);
      }

      // DRY_RUN mode
      if (isDryRun) {
        console.error('[Instagram MCP] DRY_RUN mode - no actual posting');
        console.error('--- CAPTION ---');
        console.error(input.caption);
        console.error('--- END CAPTION ---');

        return {
          content: [
            {
              type: 'text',
              text: JSON.stringify({
                success: true,
                dry_run: true,
                message: 'DRY_RUN: Post validated. Set dry_run=false to actually post.',
                caption_preview: input.caption.substring(0, 100) + (input.caption.length > 100 ? '...' : ''),
                character_count: input.caption.length,
                image_path: input.image_path || null,
              }, null, 2),
            },
          ],
        };
      }

      // Initialize browser
      await this.initBrowser();

      // Navigate to Instagram
      console.error('[Instagram MCP] Navigating to Instagram...');
      await this.page.goto('https://www.instagram.com', {
        waitUntil: 'domcontentloaded',
        timeout: 30000,
      });

      await this.page.waitForTimeout(2000);

      // Check if logged in
      const currentUrl = this.page.url();
      if (currentUrl.includes('/accounts/login')) {
        return {
          content: [
            {
              type: 'text',
              text: JSON.stringify({
                success: false,
                error: 'not_logged_in',
                message: 'Instagram session expired. Please log in manually in the browser.',
              }, null, 2),
            },
          ],
        };
      }

      // Click new post button
      console.error('[Instagram MCP] Opening post creator...');
      const newPostSelectors = [
        '[aria-label="New post"]',
        'svg[aria-label="New post"]',
      ];

      let newPostButton = null;
      for (const selector of newPostSelectors) {
        try {
          newPostButton = await this.page.waitForSelector(selector, { timeout: 3000 });
          if (newPostButton) break;
        } catch {
          continue;
        }
      }

      if (!newPostButton) {
        throw new Error('Could not find new post button');
      }

      await newPostButton.click();
      await this.page.waitForTimeout(2000);

      // Handle image upload if provided
      if (input.image_path && fs.existsSync(input.image_path)) {
        console.error('[Instagram MCP] Uploading image...');
        const fileInput = await this.page.waitForSelector('input[type="file"]', { timeout: 5000 });
        await fileInput.setInputFiles(input.image_path);
        await this.page.waitForTimeout(3000);

        // Click Next buttons
        const nextButton = await this.page.waitForSelector('button:has-text("Next")', { timeout: 5000 });
        await nextButton.click();
        await this.page.waitForTimeout(2000);

        const nextButton2 = await this.page.waitForSelector('button:has-text("Next")', { timeout: 5000 });
        await nextButton2.click();
        await this.page.waitForTimeout(2000);
      }

      // Add caption
      console.error('[Instagram MCP] Adding caption...');
      const captionSelectors = [
        '[aria-label="Write a caption..."]',
        'textarea[placeholder="Write a caption..."]',
      ];

      let captionArea = null;
      for (const selector of captionSelectors) {
        try {
          captionArea = await this.page.waitForSelector(selector, { timeout: 3000 });
          if (captionArea) break;
        } catch {
          continue;
        }
      }

      if (captionArea) {
        await captionArea.click();
        await this.page.keyboard.type(input.caption, { delay: 10 });
      }

      console.error('[Instagram MCP] Post ready in composer');
      console.error('[Instagram MCP] Draft ready - PAUSED for manual review');
      console.error('[Instagram MCP] To post: Click the "Share" button in the browser');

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
              message: 'Draft created successfully. Manual review required - click Share button in browser to publish.',
              character_count: input.caption.length,
              image_path: input.image_path || null,
              next_steps: [
                'Review the post in the browser window',
                'Click "Share" button to publish',
                'Or close the dialog to cancel',
              ],
            }, null, 2),
          },
        ],
      };

    } catch (error) {
      console.error('[Instagram MCP] Error:', error.message);

      return {
        content: [
          {
            type: 'text',
            text: JSON.stringify({
              success: false,
              error: error.message,
              message: 'Failed to draft Instagram post',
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
    console.error('[FB/IG MCP] Server running on stdio');
  }
}

// Start server
const server = new FacebookInstagramMCPServer();

process.on('SIGINT', async () => {
  console.error('[FB/IG MCP] Shutting down...');
  await server.cleanup();
  process.exit(0);
});

server.run().catch((error) => {
  console.error('[FB/IG MCP] Fatal error:', error);
  process.exit(1);
});
