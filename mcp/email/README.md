# Email MCP Server

Gmail API integration for the AI Employee Vault.

## Features

- ✅ Send emails via Gmail API
- ✅ Create draft emails
- ✅ Search emails with Gmail query syntax
- ✅ OAuth2 authentication
- ✅ DRY_RUN mode for testing

## Installation

```bash
cd mcp/email
npm install
```

## Configuration

### 1. Set up Gmail API credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable Gmail API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download credentials JSON
6. Save to `secure/gmail_credentials.json`

### 2. Authenticate

Run the gmail_watcher.py once to generate token:

```bash
python gmail_watcher.py
```

This will:
- Open browser for OAuth consent
- Generate `secure/gmail_token.json`
- Token is reused by MCP server

### 3. Environment Variables

Add to `.env`:

```bash
GMAIL_CREDENTIALS_PATH=secure/gmail_credentials.json
GMAIL_TOKEN_PATH=secure/gmail_token.json
DRY_RUN=true  # Set to false for live mode
```

### 4. Register MCP Server

Add to `.claude.json`:

```json
{
  "mcpServers": {
    "email-mcp": {
      "command": "node",
      "args": ["mcp/email/index.js"],
      "env": {
        "GMAIL_CREDENTIALS_PATH": "secure/gmail_credentials.json",
        "GMAIL_TOKEN_PATH": "secure/gmail_token.json",
        "DRY_RUN": "true"
      }
    }
  }
}
```

Or use Claude CLI:

```bash
claude mcp add email-mcp -- node ./mcp/email/index.js
```

## Tools

### send_email

Send an email via Gmail API.

**Parameters:**
- `to` (string, required): Recipient email address
- `subject` (string, required): Email subject
- `body` (string, required): Email body content

**Example:**
```javascript
{
  "to": "recipient@example.com",
  "subject": "Meeting Reminder",
  "body": "Don't forget our meeting tomorrow at 2 PM."
}
```

**Response:**
```json
{
  "success": true,
  "message_id": "18f1234567890abc",
  "to": "recipient@example.com",
  "subject": "Meeting Reminder"
}
```

### draft_email

Create a draft email in Gmail.

**Parameters:**
- `to` (string, required): Recipient email address
- `subject` (string, required): Email subject
- `body` (string, required): Email body content

**Example:**
```javascript
{
  "to": "recipient@example.com",
  "subject": "Draft: Project Update",
  "body": "Here's the latest update on the project..."
}
```

**Response:**
```json
{
  "success": true,
  "draft_id": "r-1234567890",
  "to": "recipient@example.com",
  "subject": "Draft: Project Update"
}
```

### search_emails

Search emails using Gmail query syntax.

**Parameters:**
- `query` (string, required): Gmail search query
- `max_results` (number, optional): Maximum results (default: 10)

**Query Examples:**
- `"is:unread"` - Unread emails
- `"from:example@gmail.com"` - From specific sender
- `"subject:urgent"` - Subject contains "urgent"
- `"is:important is:unread"` - Important unread emails
- `"after:2024/01/01"` - Emails after date

**Example:**
```javascript
{
  "query": "is:unread from:client@example.com",
  "max_results": 5
}
```

**Response:**
```json
{
  "success": true,
  "results": [
    {
      "id": "18f1234567890abc",
      "subject": "Project Update",
      "from": "client@example.com",
      "date": "Mon, 16 Mar 2026 14:30:00 +0000",
      "snippet": "Here's the latest update on the project..."
    }
  ],
  "count": 1
}
```

## DRY_RUN Mode

When `DRY_RUN=true`:
- No actual emails sent
- No drafts created
- Search returns sample data
- All operations logged to stderr

Perfect for testing without side effects.

## Testing

```bash
# Test in DRY_RUN mode
DRY_RUN=true node index.js

# Test with Claude CLI
claude "Use email-mcp to search for unread emails"
```

## Troubleshooting

### "Gmail API not initialized"

**Cause:** Missing credentials or token

**Solution:**
1. Verify `secure/gmail_credentials.json` exists
2. Run `python gmail_watcher.py` to generate token
3. Check `secure/gmail_token.json` exists

### "Token expired"

**Cause:** OAuth token needs refresh

**Solution:**
1. Delete `secure/gmail_token.json`
2. Run `python gmail_watcher.py` to re-authenticate
3. New token will be generated

### "Permission denied"

**Cause:** Gmail API not enabled or insufficient scopes

**Solution:**
1. Enable Gmail API in Google Cloud Console
2. Ensure OAuth scopes include:
   - `https://www.googleapis.com/auth/gmail.send`
   - `https://www.googleapis.com/auth/gmail.readonly`
   - `https://www.googleapis.com/auth/gmail.compose`

## Security

- ✅ Credentials stored in `secure/` folder (gitignored)
- ✅ OAuth2 authentication (no passwords)
- ✅ Token refresh automatic
- ✅ DRY_RUN mode for safe testing
- ✅ All operations logged

## Integration with AI Employee

The Email MCP is used by:
- `send-approved-email` skill - Execute approved email sends
- `triage-email` skill - Search and analyze emails
- CEO briefing - Email delivery (future)

## Performance

- Send email: <2 seconds
- Create draft: <2 seconds
- Search emails: <3 seconds (depends on results)

## Limitations

- Gmail API rate limits apply (250 quota units/user/second)
- Maximum 10 MB attachment size (not implemented yet)
- Plain text emails only (HTML support future)

## Future Enhancements

- [ ] HTML email support
- [ ] Attachment handling
- [ ] Email templates
- [ ] Batch operations
- [ ] Label management
- [ ] Thread handling

---

**Status:** ✅ Production Ready
**Version:** 1.0.0
**Last Updated:** 2026-03-16
