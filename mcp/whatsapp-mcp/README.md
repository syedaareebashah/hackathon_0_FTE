# WhatsApp MCP Server

Model Context Protocol server for WhatsApp Web automation.

## Installation

```bash
npm install
```

## Dependencies

- `@modelcontextprotocol/sdk` - MCP protocol implementation
- `playwright` - Browser automation for WhatsApp Web
- `zod` - Schema validation

## Configuration

The server uses a persistent browser context to maintain WhatsApp Web session:
- Session directory: `../../secure/whatsapp_session/`
- Headless mode: `false` (visible browser for debugging)

## Tools

### send_whatsapp_message

Send a WhatsApp message to a contact.

**Parameters:**
- `to_chat` (string, required) - Contact name or phone number as it appears in WhatsApp
- `text` (string, required) - Message text to send (1-5000 characters)
- `dry_run` (boolean, optional) - If true, only simulate without sending (default: true)

**Example:**
```json
{
  "to_chat": "John Doe",
  "text": "Hi! Thanks for reaching out. I'll get back to you shortly.",
  "dry_run": false
}
```

**Response (Success):**
```json
{
  "success": true,
  "message": "Message sent successfully to John Doe",
  "timestamp": "2026-02-17T10:30:00.000Z",
  "dry_run": false
}
```

**Response (Error):**
```json
{
  "success": false,
  "error": "Contact not found: John Doe",
  "retry_possible": false
}
```

## First-Time Setup

1. Start the MCP server (it will be started automatically by Claude)
2. The browser will open to WhatsApp Web
3. Scan the QR code with your phone
4. Session will be saved for future use

## Usage with Claude

Register the server:
```bash
claude mcp add whatsapp-mcp -- node ./mcp/whatsapp-mcp/index.js
```

Or add to Claude config manually:
```json
{
  "mcpServers": {
    "whatsapp-mcp": {
      "command": "node",
      "args": ["./mcp/whatsapp-mcp/index.js"],
      "cwd": "/path/to/AI_Employee_Vault/mcp/whatsapp-mcp"
    }
  }
}
```

## Environment Variables

- `DRY_RUN` - Set to `false` to enable actual sending (default: `true`)

## Security

- Session data stored in `secure/whatsapp_session/` (gitignored)
- Default dry_run mode prevents accidental sends
- All operations logged

## Troubleshooting

### Session Expired
If you see "WhatsApp Web not authenticated":
1. The browser will show the QR code
2. Scan it with your phone
3. Session will be saved automatically

### Contact Not Found
- Ensure the contact name matches exactly as shown in WhatsApp
- Try using the phone number instead (with country code)
- Check that the contact exists in your WhatsApp

### Browser Issues
- Ensure Chromium is installed: `npx playwright install chromium`
- Check that the session directory has write permissions
- Try deleting `secure/whatsapp_session/` and re-authenticating
