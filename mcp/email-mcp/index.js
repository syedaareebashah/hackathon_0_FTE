#!/usr/bin/env node
/**
 * Email MCP Server
 * Provides Gmail integration via Google APIs
 */

import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from '@modelcontextprotocol/sdk/types.js';
import { z } from 'zod';
import { google } from 'googleapis';
import fs from 'fs/promises';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Configuration
const DRY_RUN = process.env.DRY_RUN !== 'false';
const CREDENTIALS_PATH = process.env.GMAIL_CREDENTIALS_PATH || path.join(__dirname, '../../secure/gmail_credentials.json');
const TOKEN_PATH = path.join(__dirname, '../../secure/gmail_token.json');

// Tool input schemas
const DraftEmailSchema = z.object({
  to: z.string().email().describe('Recipient email address'),
  subject: z.string().min(1).describe('Email subject'),
  body: z.string().min(1).describe('Email body content'),
  dry_run: z.boolean().optional().default(true).describe('If true, only preview without sending'),
});

const SendEmailSchema = z.object({
  to: z.string().email().describe('Recipient email address'),
  subject: z.string().min(1).describe('Email subject'),
  body: z.string().min(1).describe('Email body content'),
  attachment: z.string().optional().describe('Optional file path for attachment'),
  dry_run: z.boolean().optional().default(true).describe('If true, only preview without sending'),
});

class EmailMCPServer {
  constructor() {
    this.server = new Server(
      {
        name: 'email-mcp',
        version: '1.0.0',
      },
      {
        capabilities: {
          tools: {},
        },
      }
    );

    this.gmailService = null;
    this.setupHandlers();
  }

  setupHandlers() {
    // List available tools
    this.server.setRequestHandler(ListToolsRequestSchema, async () => ({
      tools: [
        {
          name: 'draft_email',
          description: 'Draft an email without sending it. Requires Gmail API credentials.',
          inputSchema: {
            type: 'object',
            properties: {
              to: {
                type: 'string',
                description: 'Recipient email address',
                format: 'email',
              },
              subject: {
                type: 'string',
                description: 'Email subject',
                minLength: 1,
              },
              body: {
                type: 'string',
                description: 'Email body content',
                minLength: 1,
              },
              dry_run: {
                type: 'boolean',
                description: 'If true, only preview without creating draft (default: true)',
                default: true,
              },
            },
            required: ['to', 'subject', 'body'],
          },
        },
        {
          name: 'send_email',
          description: 'Send an email to the specified recipient. Requires Gmail API credentials.',
          inputSchema: {
            type: 'object',
            properties: {
              to: {
                type: 'string',
                description: 'Recipient email address',
                format: 'email',
              },
              subject: {
                type: 'string',
                description: 'Email subject',
                minLength: 1,
              },
              body: {
                type: 'string',
                description: 'Email body content',
                minLength: 1,
              },
              attachment: {
                type: 'string',
                description: 'Optional file path for attachment',
              },
              dry_run: {
                type: 'boolean',
                description: 'If true, only preview without sending (default: true)',
                default: true,
              },
            },
            required: ['to', 'subject', 'body'],
          },
        },
      ],
    }));

    // Handle tool calls
    this.server.setRequestHandler(CallToolRequestSchema, async (request) => {
      if (request.params.name === 'draft_email') {
        return await this.handleDraftEmail(request.params.arguments);
      } else if (request.params.name === 'send_email') {
        return await this.handleSendEmail(request.params.arguments);
      }

      throw new Error(`Unknown tool: ${request.params.name}`);
    });
  }

  async initializeGmailService() {
    if (this.gmailService) return;

    try {
      console.error('[Email MCP] Initializing Gmail service...');

      const credentials = JSON.parse(await fs.readFile(CREDENTIALS_PATH, 'utf8'));
      const token = JSON.parse(await fs.readFile(TOKEN_PATH, 'utf8'));

      const { client_secret, client_id, redirect_uris } = credentials.installed || credentials.web;
      const oAuth2Client = new google.auth.OAuth2(client_id, client_secret, redirect_uris[0]);

      oAuth2Client.setCredentials(token);

      this.gmailService = google.gmail({ version: 'v1', auth: oAuth2Client });

      console.error('[Email MCP] Gmail service initialized successfully');
    } catch (error) {
      console.error('[Email MCP] Failed to initialize Gmail service:', error.message);
      throw new Error(`Gmail initialization failed: ${error.message}`);
    }
  }

  createMessage(to, subject, body) {
    const message = [
      `From: me`,
      `To: ${to}`,
      `Subject: ${subject}`,
      '',
      body
    ].join('\n');

    return Buffer.from(message).toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  }

  async handleDraftEmail(args) {
    try {
      const input = DraftEmailSchema.parse(args);
      const isDryRun = input.dry_run ?? DRY_RUN;

      console.error(`[Email MCP] Draft email request (dry_run: ${isDryRun})`);
      console.error(`[Email MCP] To: ${input.to}`);
      console.error(`[Email MCP] Subject: ${input.subject}`);

      // DRY_RUN mode
      if (isDryRun) {
        console.error('[Email MCP] DRY_RUN mode - no actual draft creation');
        console.error('--- EMAIL PREVIEW ---');
        console.error(`To: ${input.to}`);
        console.error(`Subject: ${input.subject}`);
        console.error(`Body: ${input.body}`);
        console.error('--- END PREVIEW ---');

        return {
          content: [
            {
              type: 'text',
              text: JSON.stringify({
                success: true,
                dry_run: true,
                message: 'DRY_RUN: Email validated. Set dry_run=false to create draft.',
                to: input.to,
                subject: input.subject,
                body_preview: input.body.substring(0, 100) + (input.body.length > 100 ? '...' : ''),
              }, null, 2),
            },
          ],
        };
      }

      // Initialize Gmail service
      await this.initializeGmailService();

      // Create draft
      const rawMessage = this.createMessage(input.to, input.subject, input.body);

      const result = await this.gmailService.users.drafts.create({
        userId: 'me',
        requestBody: {
          message: {
            raw: rawMessage
          }
        }
      });

      console.error('[Email MCP] Draft created successfully');

      return {
        content: [
          {
            type: 'text',
            text: JSON.stringify({
              success: true,
              message: 'Draft created successfully',
              draft_id: result.data.id,
              to: input.to,
              subject: input.subject,
            }, null, 2),
          },
        ],
      };

    } catch (error) {
      console.error('[Email MCP] Error:', error.message);

      return {
        content: [
          {
            type: 'text',
            text: JSON.stringify({
              success: false,
              error: error.message,
              message: 'Failed to draft email',
            }, null, 2),
          },
        ],
        isError: true,
      };
    }
  }

  async handleSendEmail(args) {
    try {
      const input = SendEmailSchema.parse(args);
      const isDryRun = input.dry_run ?? DRY_RUN;

      console.error(`[Email MCP] Send email request (dry_run: ${isDryRun})`);
      console.error(`[Email MCP] To: ${input.to}`);
      console.error(`[Email MCP] Subject: ${input.subject}`);
      if (input.attachment) {
        console.error(`[Email MCP] Attachment: ${input.attachment}`);
      }

      // DRY_RUN mode
      if (isDryRun) {
        console.error('[Email MCP] DRY_RUN mode - no actual sending');
        console.error('--- EMAIL PREVIEW ---');
        console.error(`To: ${input.to}`);
        console.error(`Subject: ${input.subject}`);
        console.error(`Body: ${input.body}`);
        if (input.attachment) {
          console.error(`Attachment: ${input.attachment}`);
        }
        console.error('--- END PREVIEW ---');

        return {
          content: [
            {
              type: 'text',
              text: JSON.stringify({
                success: true,
                dry_run: true,
                message: 'DRY_RUN: Email validated. Set dry_run=false to send.',
                to: input.to,
                subject: input.subject,
                body_preview: input.body.substring(0, 100) + (input.body.length > 100 ? '...' : ''),
                attachment: input.attachment || null,
              }, null, 2),
            },
          ],
        };
      }

      // Initialize Gmail service
      await this.initializeGmailService();

      // Send email
      const rawMessage = this.createMessage(input.to, input.subject, input.body);

      const result = await this.gmailService.users.messages.send({
        userId: 'me',
        requestBody: {
          raw: rawMessage
        }
      });

      console.error('[Email MCP] Email sent successfully');

      return {
        content: [
          {
            type: 'text',
            text: JSON.stringify({
              success: true,
              message: 'Email sent successfully',
              message_id: result.data.id,
              to: input.to,
              subject: input.subject,
            }, null, 2),
          },
        ],
      };

    } catch (error) {
      console.error('[Email MCP] Error:', error.message);

      return {
        content: [
          {
            type: 'text',
            text: JSON.stringify({
              success: false,
              error: error.message,
              message: 'Failed to send email',
            }, null, 2),
          },
        ],
        isError: true,
      };
    }
  }

  async run() {
    const transport = new StdioServerTransport();
    await this.server.connect(transport);
    console.error('[Email MCP] Server running on stdio');
  }
}

// Start server
const server = new EmailMCPServer();

process.on('SIGINT', () => {
  console.error('[Email MCP] Shutting down...');
  process.exit(0);
});

server.run().catch((error) => {
  console.error('[Email MCP] Fatal error:', error);
  process.exit(1);
});
