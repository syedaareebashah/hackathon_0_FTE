# Email MCP Setup Guide

Quick setup guide for the Email MCP server.

## Quick Start (5 minutes)

### 1. Install Dependencies

```bash
cd mcp/email
npm install
```

### 2. Set Up Gmail API

#### Option A: Use Existing Gmail Watcher Credentials

If you already have `gmail_watcher.py` working:

```bash
# Credentials and token already exist in secure/
# Just register the MCP server (step 4)
```

#### Option B: Set Up From Scratch

1. **Enable Gmail API:**
   - Go to https://console.cloud.google.com/
   - Create project or select existing
   - Enable "Gmail API"
   - Create OAuth 2.0 credentials (Desktop app)
   - Download JSON as `secure/gmail_credentials.json`

2. **Generate Token:**
   ```bash
   python gmail_watcher.py
   ```
   - Opens browser for OAuth consent
   - Generates `secure/gmail_token.json`
   - Token is reused by MCP server

### 3. Configure Environment

Add to `.env`:

```bash
GMAIL_CREDENTIALS_PATH=secure/gmail_credentials.json
GMAIL_TOKEN_PATH=secure/gmail_token.json
DRY_RUN=true  # Set to false for live emails
```

### 4. Register MCP Server

Already added to `.claude.json`:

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

Or register manually:

```bash
claude mcp add email-mcp -- node ./mcp/email/index.js
```

### 5. Test

```bash
# Test in DRY_RUN mode
cd mcp/email
DRY_RUN=true node index.js

# Test with Claude
claude "Use email-mcp to search for unread emails"
```

## Usage Examples

### Send Email

```javascript
// Via Claude
"Use email-mcp to send an email to test@example.com with subject 'Test' and body 'Hello'"

// Direct tool call
{
  "tool": "send_email",
  "arguments": {
    "to": "recipient@example.com",
    "subject": "Meeting Reminder",
    "body": "Don't forget our meeting tomorrow at 2 PM."
  }
}
```

### Create Draft

```javascript
{
  "tool": "draft_email",
  "arguments": {
    "to": "recipient@example.com",
    "subject": "Draft: Project Update",
    "body": "Here's the latest update..."
  }
}
```

### Search Emails

```javascript
{
  "tool": "search_emails",
  "arguments": {
    "query": "is:unread from:client@example.com",
    "max_results": 5
  }
}
```

## Gmail Query Syntax

Common queries:
- `is:unread` - Unread emails
- `is:important` - Important emails
- `from:example@gmail.com` - From specific sender
- `to:me` - Sent to you
- `subject:urgent` - Subject contains "urgent"
- `has:attachment` - Has attachments
- `after:2024/01/01` - After date
- `before:2024/12/31` - Before date
- `label:inbox` - In inbox

Combine with AND:
- `is:unread from:client@example.com`
- `is:important has:attachment`

## DRY_RUN Mode

**Default:** `DRY_RUN=true` (safe testing)

When enabled:
- ✅ No actual emails sent
- ✅ No drafts created
- ✅ Search returns sample data
- ✅ All operations logged

**Enable live mode:**
```bash
# In .claude.json
"DRY_RUN": "false"
```

## Troubleshooting

### "Gmail API not initialized"

```bash
# Check credentials exist
ls -la secure/gmail_credentials.json

# Check token exists
ls -la secure/gmail_token.json

# Regenerate token
python gmail_watcher.py
```

### "Token expired"

```bash
# Delete old token
rm secure/gmail_token.json

# Regenerate
python gmail_watcher.py
```

### "Permission denied"

1. Enable Gmail API in Google Cloud Console
2. Ensure OAuth scopes include:
   - `gmail.send`
   - `gmail.readonly`
   - `gmail.compose`

## Integration with Skills

The Email MCP is used by:

1. **send-approved-email** - Execute approved email sends
2. **triage-email** - Search and analyze emails
3. **generate-ceo-briefing** - Email delivery (future)

## Security

- ✅ OAuth2 (no passwords stored)
- ✅ Credentials in `secure/` (gitignored)
- ✅ Token auto-refresh
- ✅ DRY_RUN mode default
- ✅ All operations logged

## Performance

- Send email: <2 seconds
- Create draft: <2 seconds
- Search: <3 seconds

## Next Steps

1. ✅ Install dependencies: `cd mcp/email && npm install`
2. ✅ Set up Gmail API credentials
3. ✅ Generate token: `python gmail_watcher.py`
4. ✅ Test in DRY_RUN mode
5. ⏳ Enable live mode when ready

---

**Status:** ✅ Ready to Use
**Version:** 1.0.0
**Last Updated:** 2026-03-16
