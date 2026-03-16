#!/usr/bin/env node

/**
 * Email MCP Server
 * Gmail API integration for sending, drafting, and searching emails
 */

const { Server } = require('@modelcontextprotocol/sdk/server/index.js');
const { StdioServerTransport } = require('@modelcontextprotocol/sdk/server/stdio.js');
const { CallToolRequestSchema, ListToolsRequestSchema } = require('@modelcontextprotocol/sdk/types.js');
const { google } = require('googleapis');
const { z } = require('zod');
const fs = require('fs').promises;
const path = require('path');

// Configuration
const DRY_RUN = process.env.DRY_RUN === 'true';
const CREDENTIALS_PATH = process.env.GMAIL_CREDENTIALS_PATH || path.join(process.cwd(), 'secure', 'gmail_credentials.json');
const TOKEN_PATH = process.env.GMAIL_TOKEN_PATH || path.join(process.cwd(), 'secure', 'gmail_token.json');

// Gmail API setup
let gmail = null;
let auth = null;

/**
 * Initialize Gmail API client
 */
async function initializeGmail() {
  if (DRY_RUN) {
    console.error('[DRY_RUN] Gmail API initialization skipped');
    return;
  }

  try {
    // Load credentials
    const credentials = JSON.parse(await fs.readFile(CREDENTIALS_PATH, 'utf8'));
    const { client_secret, client_id, redirect_uris } = credentials.installed || credentials.web;

    // Create OAuth2 client
    const oAuth2Client = new google.auth.OAuth2(client_id, client_secret, redirect_uris[0]);

    // Load token
    try {
      const token = JSON.parse(await fs.readFile(TOKEN_PATH, 'utf8'));
      oAuth2Client.setCredentials(token);
    } catch (err) {
      console.error('[ERROR] Gmail token not found. Please run authentication first.');
      console.error('[ERROR] Token path:', TOKEN_PATH);
      return;
    }

    auth = oAuth2Client;
    gmail = google.gmail({ version: 'v1', auth: oAuth2Client });
    console.error('[INFO] Gmail API initialized successfully');
  } catch (error) {
    console.error('[ERROR] Failed to initialize Gmail API:', error.message);
  }
}

/**
 * Create email message in base64 format
 */
function createMessage(to, subject, body) {
  const message = [
    `To: ${to}`,
    `Subject: ${subject}`,
    'Content-Type: text/plain; charset=utf-8',
    '',
    body
  ].join('\n');

  return Buffer.from(message).toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}

/**
 * Send email via Gmail API
 */
async function sendEmail(to, subject, body) {
  if (DRY_RUN) {
    console.error('[DRY_RUN] Would send email:');
    console.error(`  To: ${to}`);
    console.error(`  Subject: ${subject}`);
    console.error(`  Body: ${body.substring(0, 100)}...`);
    return {
      success: true,
      message_id: 'dry_run_' + Date.now(),
      dry_run: true
    };
  }

  if (!gmail) {
    throw new Error('Gmail API not initialized. Check credentials and token.');
  }

  try {
    const raw = createMessage(to, subject, body);
    const response = await gmail.users.messages.send({
      userId: 'me',
      requestBody: { raw }
    });

    console.error('[INFO] Email sent successfully:', response.data.id);
    return {
      success: true,
      message_id: response.data.id,
      to,
      subject
    };
  } catch (error) {
    console.error('[ERROR] Failed to send email:', error.message);
    throw error;
  }
}

/**
 * Create draft email via Gmail API
 */
async function draftEmail(to, subject, body) {
  if (DRY_RUN) {
    console.error('[DRY_RUN] Would create draft:');
    console.error(`  To: ${to}`);
    console.error(`  Subject: ${subject}`);
    console.error(`  Body: ${body.substring(0, 100)}...`);
    return {
      success: true,
      draft_id: 'dry_run_draft_' + Date.now(),
      dry_run: true
    };
  }

  if (!gmail) {
    throw new Error('Gmail API not initialized. Check credentials and token.');
  }

  try {
    const raw = createMessage(to, subject, body);
    const response = await gmail.users.drafts.create({
      userId: 'me',
      requestBody: {
        message: { raw }
      }
    });

    console.error('[INFO] Draft created successfully:', response.data.id);
    return {
      success: true,
      draft_id: response.data.id,
      to,
      subject
    };
  } catch (error) {
    console.error('[ERROR] Failed to create draft:', error.message);
    throw error;
  }
}

/**
 * Search emails via Gmail API
 */
async function searchEmails(query, maxResults = 10) {
  if (DRY_RUN) {
    console.error('[DRY_RUN] Would search emails with query:', query);
    return {
      success: true,
      results: [
        {
          id: 'dry_run_msg_1',
          subject: 'Sample Email 1',
          from: 'sender@example.com',
          snippet: 'This is a sample email for dry run testing...'
        }
      ],
      dry_run: true
    };
  }

  if (!gmail) {
    throw new Error('Gmail API not initialized. Check credentials and token.');
  }

  try {
    const response = await gmail.users.messages.list({
      userId: 'me',
      q: query,
      maxResults
    });

    const messages = response.data.messages || [];
    const results = [];

    // Fetch details for each message
    for (const message of messages.slice(0, maxResults)) {
      const details = await gmail.users.messages.get({
        userId: 'me',
        id: message.id,
        format: 'metadata',
        metadataHeaders: ['From', 'Subject', 'Date']
      });

      const headers = details.data.payload.headers;
      results.push({
        id: message.id,
        subject: headers.find(h => h.name === 'Subject')?.value || '(no subject)',
        from: headers.find(h => h.name === 'From')?.value || '(unknown)',
        date: headers.find(h => h.name === 'Date')?.value || '',
        snippet: details.data.snippet
      });
    }

    console.error(`[INFO] Found ${results.length} emails matching query: ${query}`);
    return {
      success: true,
      results,
      count: results.length
    };
  } catch (error) {
    console.error('[ERROR] Failed to search emails:', error.message);
    throw error;
  }
}

/**
 * Main MCP Server
 */
async function main() {
  console.error('[INFO] Starting Email MCP Server');
  console.error('[INFO] DRY_RUN:', DRY_RUN);
  console.error('[INFO] Credentials path:', CREDENTIALS_PATH);
  console.error('[INFO] Token path:', TOKEN_PATH);

  // Initialize Gmail API
  await initializeGmail();

  const server = new Server(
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

  // List available tools
  server.setRequestHandler(ListToolsRequestSchema, async () => {
    return {
      tools: [
        {
          name: 'send_email',
          description: 'Send an email via Gmail API',
          inputSchema: {
            type: 'object',
            properties: {
              to: {
                type: 'string',
                description: 'Recipient email address',
              },
              subject: {
                type: 'string',
                description: 'Email subject',
              },
              body: {
                type: 'string',
                description: 'Email body content',
              },
            },
            required: ['to', 'subject', 'body'],
          },
        },
        {
          name: 'draft_email',
          description: 'Create a draft email in Gmail',
          inputSchema: {
            type: 'object',
            properties: {
              to: {
                type: 'string',
                description: 'Recipient email address',
              },
              subject: {
                type: 'string',
                description: 'Email subject',
              },
              body: {
                type: 'string',
                description: 'Email body content',
              },
            },
            required: ['to', 'subject', 'body'],
          },
        },
        {
          name: 'search_emails',
          description: 'Search emails in Gmail using query syntax',
          inputSchema: {
            type: 'object',
            properties: {
              query: {
                type: 'string',
                description: 'Gmail search query (e.g., "is:unread from:example@gmail.com")',
              },
              max_results: {
                type: 'number',
                description: 'Maximum number of results to return (default: 10)',
                default: 10,
              },
            },
            required: ['query'],
          },
        },
      ],
    };
  });

  // Handle tool calls
  server.setRequestHandler(CallToolRequestSchema, async (request) => {
    const { name, arguments: args } = request.params;

    try {
      switch (name) {
        case 'send_email': {
          const result = await sendEmail(args.to, args.subject, args.body);
          return {
            content: [
              {
                type: 'text',
                text: JSON.stringify(result, null, 2),
              },
            ],
          };
        }

        case 'draft_email': {
          const result = await draftEmail(args.to, args.subject, args.body);
          return {
            content: [
              {
                type: 'text',
                text: JSON.stringify(result, null, 2),
              },
            ],
          };
        }

        case 'search_emails': {
          const result = await searchEmails(args.query, args.max_results || 10);
          return {
            content: [
              {
                type: 'text',
                text: JSON.stringify(result, null, 2),
              },
            ],
          };
        }

        default:
          throw new Error(`Unknown tool: ${name}`);
      }
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: JSON.stringify({
              success: false,
              error: error.message,
            }, null, 2),
          },
        ],
        isError: true,
      };
    }
  });

  // Start server
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error('[INFO] Email MCP Server running');
}

main().catch((error) => {
  console.error('[FATAL]', error);
  process.exit(1);
});
