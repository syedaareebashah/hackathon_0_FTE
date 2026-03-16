#!/usr/bin/env node
/**
 * WhatsApp MCP Server
 * Provides WhatsApp Web automation for sending messages via MCP protocol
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
const SESSION_DIR = path.join(__dirname, '../../secure/whatsapp_session');
const DRY_RUN = process.env.DRY_RUN !== 'false'; // Default to true for safety

// Ensure session directory exists
if (!fs.existsSync(SESSION_DIR)) {
  fs.mkdirSync(SESSION_DIR, { recursive: true });
}

// Tool input schemas
const SendWhatsAppMessageSchema = z.object({
  to_chat: z.string().min(1).describe('Contact name or phone number as it appears in WhatsApp'),
  text: z.string().min(1).max(5000).describe('Message text to send'),
  dry_run: z.boolean().optional().default(true).describe('If true, only simulate without sending'),
});

class WhatsAppMCPServer {
  constructor() {
    this.server = new Server(
      {
        name: 'whatsapp-mcp',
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
          name: 'send_whatsapp_message',
          description: 'Send a WhatsApp message to a contact. Requires active WhatsApp Web session.',
          inputSchema: {
            type: 'object',
            properties: {
              to_chat: {
                type: 'string',
                description: 'Contact name or phone number as it appears in WhatsApp',
                minLength: 1,
              },
              text: {
                type: 'string',
                description: 'Message text to send',
                minLength: 1,
                maxLength: 5000,
              },
              dry_run: {
                type: 'boolean',
                description: 'If true, only simulate without sending (default: true)',
                default: true,
              },
            },
            required: ['to_chat', 'text'],
          },
        },
      ],
    }));

    // Handle tool calls
    this.server.setRequestHandler(CallToolRequestSchema, async (request) => {
      if (request.params.name === 'send_whatsapp_message') {
        return await this.handleSendMessage(request.params.arguments);
      }

      throw new Error(`Unknown tool: ${request.params.name}`);
    });
  }

  async ensureBrowser() {
    if (!this.context || !this.page) {
      this.context = await chromium.launchPersistentContext(SESSION_DIR, {
        headless: false, // Keep visible for debugging
        args: ['--no-sandbox'],
      });

      this.page = this.context.pages()[0] || await this.context.newPage();
    }
  }

  async handleSendMessage(args) {
    try {
      // Validate input
      const params = SendWhatsAppMessageSchema.parse(args);
      const isDryRun = params.dry_run ?? DRY_RUN;

      if (isDryRun) {
        return {
          content: [
            {
              type: 'text',
              text: JSON.stringify({
                success: true,
                dry_run: true,
                message: `[DRY RUN] Would send WhatsApp message to: ${params.to_chat}`,
                text_preview: params.text.substring(0, 100) + (params.text.length > 100 ? '...' : ''),
                timestamp: new Date().toISOString(),
              }, null, 2),
            },
          ],
        };
      }

      // Ensure browser is running
      await this.ensureBrowser();

      // Navigate to WhatsApp Web if not already there
      if (!this.page.url().includes('web.whatsapp.com')) {
        await this.page.goto('https://web.whatsapp.com');
      }

      // Wait for WhatsApp to load (either QR code or chat list)
      try {
        await this.page.waitForSelector('div[data-testid="chat-list"]', { timeout: 15000 });
      } catch (error) {
        return {
          content: [
            {
              type: 'text',
              text: JSON.stringify({
                success: false,
                error: 'WhatsApp Web not authenticated. Please scan QR code.',
                retry_possible: true,
              }, null, 2),
            },
          ],
        };
      }

      // Search for the contact
      const searchBox = await this.page.waitForSelector('div[data-testid="chat-list-search"]', { timeout: 5000 });
      await searchBox.click();

      const searchInput = await this.page.waitForSelector('div[contenteditable="true"][data-tab="3"]', { timeout: 5000 });
      await searchInput.fill(params.to_chat);
      await this.page.waitForTimeout(1000); // Wait for search results

      // Click on the first search result
      try {
        const chatResult = await this.page.waitForSelector('div[data-testid="cell-frame-container"]', { timeout: 5000 });
        await chatResult.click();
        await this.page.waitForTimeout(500);
      } catch (error) {
        return {
          content: [
            {
              type: 'text',
              text: JSON.stringify({
                success: false,
                error: `Contact not found: ${params.to_chat}`,
                retry_possible: false,
              }, null, 2),
            },
          ],
        };
      }

      // Type the message
      const messageBox = await this.page.waitForSelector('div[contenteditable="true"][data-tab="10"]', { timeout: 5000 });
      await messageBox.click();
      await messageBox.fill(params.text);
      await this.page.waitForTimeout(500);

      // Send the message
      const sendButton = await this.page.waitForSelector('button[data-testid="compose-btn-send"]', { timeout: 5000 });
      await sendButton.click();

      // Wait a moment to ensure message is sent
      await this.page.waitForTimeout(1000);

      return {
        content: [
          {
            type: 'text',
            text: JSON.stringify({
              success: true,
              message: `Message sent successfully to ${params.to_chat}`,
              timestamp: new Date().toISOString(),
              dry_run: false,
            }, null, 2),
          },
        ],
      };

    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: JSON.stringify({
              success: false,
              error: error.message,
              stack: error.stack,
              retry_possible: true,
            }, null, 2),
          },
        ],
      };
    }
  }

  async cleanup() {
    if (this.context) {
      await this.context.close();
    }
  }

  async run() {
    const transport = new StdioServerTransport();
    await this.server.connect(transport);

    // Handle cleanup on exit
    process.on('SIGINT', async () => {
      await this.cleanup();
      process.exit(0);
    });

    process.on('SIGTERM', async () => {
      await this.cleanup();
      process.exit(0);
    });
  }
}

// Start the server
const server = new WhatsAppMCPServer();
server.run().catch(console.error);
