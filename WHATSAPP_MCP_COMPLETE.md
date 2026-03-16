# WhatsApp MCP - Silver Tier Complete ✅

## Implementation Status

### ✅ MCP Server
- **Location**: `mcp/whatsapp-mcp/index.js`
- **Dependencies**: Installed (Playwright, MCP SDK, Zod)
- **Session Storage**: `secure/whatsapp_session/`
- **Registered**: Added to `.claude.json`

### ✅ Tool Available
**Tool Name**: `send_whatsapp_message`

**Parameters**:
- `to_chat` (string): Contact name or phone number as it appears in WhatsApp
- `text` (string): Message text to send (1-5000 characters)
- `dry_run` (boolean, optional): If true, only simulate without sending (default: true)

**Example Usage**:
```json
{
  "to_chat": "John Doe",
  "text": "Thanks for your message! I'll get back to you soon.",
  "dry_run": false
}
```

### ✅ Agent Skill
- **Location**: `.claude/skills/send-approved-whatsapp/SKILL.md`
- **Trigger**: Files in `/Approved` folder with `type: whatsapp_send`
- **Safety**: Checks DRY_RUN, validates sensitive content
- **Logging**: Logs to `/Logs/`, moves files to `/Done/` or `/Rejected/`

## Configuration

### Environment Variables
```bash
DRY_RUN=true  # Set to 'false' for actual sending
```

### MCP Server Config (.claude.json)
```json
{
  "mcpServers": {
    "whatsapp-mcp": {
      "command": "node",
      "args": ["mcp/whatsapp-mcp/index.js"],
      "env": {
        "DRY_RUN": "true"
      }
    }
  }
}
```

## Usage Workflow

### 1. Initial Setup (One-time)
```bash
# Navigate to WhatsApp MCP directory
cd mcp/whatsapp-mcp

# Dependencies already installed
# Session directory already created
```

### 2. Authenticate WhatsApp Web
The first time the MCP server runs, it will:
- Open a browser window
- Navigate to WhatsApp Web
- Wait for you to scan the QR code
- Save the session to `secure/whatsapp_session/`

### 3. Send Messages via Skill

**Step 1**: Create approval file in `/Approved/`

Example: `WHATSAPP_ACTION_20260222_183000.md`
```yaml
---
type: whatsapp_send
to_chat: John Doe
from_file: /Needs_Action/WHATSAPP_12345.md
priority: high
created: 2026-02-22T18:30:00.000Z
requires_approval: true
approval_date: 2026-02-22T18:35:00.000Z
approver: human_user
---

## Drafted Reply

Thanks for reaching out! I'll review your request and get back to you by tomorrow.

## Original Message

[Original message context here]
```

**Step 2**: Skill automatically processes the file
- Reads the approval file
- Checks DRY_RUN mode
- Validates content for sensitive information
- Calls `send_whatsapp_message` tool
- Logs result
- Moves file to `/Done/` or `/Rejected/`
- Updates Dashboard.md

### 4. Direct MCP Tool Usage

You can also invoke the tool directly:
```javascript
// DRY RUN (safe, no actual sending)
mcp.call_tool('send_whatsapp_message', {
  to_chat: 'John Doe',
  text: 'Test message',
  dry_run: true
});

// REAL SEND (requires DRY_RUN=false in env)
mcp.call_tool('send_whatsapp_message', {
  to_chat: 'John Doe',
  text: 'Real message',
  dry_run: false
});
```

## Safety Features

### Automatic Blocking
The skill will NOT auto-send messages containing:
- Payment amounts > $100
- Account credentials or passwords
- Legal/contractual language
- Banking details
- Social security numbers or IDs

These will be moved to `/Pending_Review/` instead.

### Rate Limiting
- 2-second delay between sends
- Maximum 20 messages per minute
- Prevents spam/abuse

### Dry Run Mode
- Default: `DRY_RUN=true` (safe mode)
- Only logs intended actions
- No actual WhatsApp messages sent
- Set to `false` only when ready for production

## Error Handling

### Session Expired
If WhatsApp Web session expires:
```json
{
  "success": false,
  "error": "WhatsApp Web not authenticated. Please scan QR code.",
  "retry_possible": true
}
```

**Solution**: Restart the MCP server to re-authenticate.

### Contact Not Found
```json
{
  "success": false,
  "error": "Contact not found: John Doe",
  "retry_possible": false
}
```

**Solution**: Verify the contact name matches exactly as it appears in WhatsApp.

### MCP Connection Issues
- Automatic retry up to 3 times
- 5-second delay between retries
- File moved to `/Pending_Retry/` if all retries fail

## Testing

### Test 1: Dry Run
```bash
# Ensure DRY_RUN is enabled
export DRY_RUN=true

# Create test approval file
# Skill will log the action without sending
```

### Test 2: Real Send (Careful!)
```bash
# Only after testing dry run thoroughly
export DRY_RUN=false

# Create approval file with test contact
# Verify message is actually sent
```

## Logging

### Success Log
Location: `/Logs/YYYY-MM-DD_whatsapp_sent.log`
```
[2026-02-22T18:35:00.000Z] [SUCCESS] WhatsApp sent to John Doe
  Message: "Thanks for reaching out! I'll review..."
  Dry Run: false
  File: /Approved/WHATSAPP_ACTION_20260222_183000.md
```

### Error Log
Location: `/Logs/YYYY-MM-DD_whatsapp_errors.log`
```
[2026-02-22T18:35:00.000Z] [ERROR] WhatsApp send failed to Jane Smith
  Error: Contact not found
  File: /Approved/WHATSAPP_ACTION_20260222_183500.md
  Retry Possible: false
```

## Dashboard Integration

After each send, Dashboard.md is updated with:
- Timestamp
- Recipient name
- Message preview (first 50 chars)
- Result (Success/Failed)
- Dry run status

## Troubleshooting

### Issue: MCP server won't start
**Solution**: Check Node.js version, ensure dependencies installed

### Issue: Browser doesn't open
**Solution**: Check Playwright installation, try `npx playwright install chromium`

### Issue: Messages not sending
**Solution**:
1. Check DRY_RUN setting
2. Verify WhatsApp Web session is active
3. Check contact name spelling
4. Review error logs

### Issue: Session keeps expiring
**Solution**: WhatsApp Web sessions can expire after inactivity. Re-scan QR code to refresh.

## Next Steps

1. **Test in Dry Run Mode**: Create test approval files and verify logging
2. **Authenticate WhatsApp**: Run MCP server and scan QR code
3. **Test Real Send**: Send a test message to yourself
4. **Monitor Logs**: Check `/Logs/` for success/error entries
5. **Update Dashboard**: Verify Dashboard.md is updated correctly

## Security Notes

- Session data stored in `secure/whatsapp_session/` (gitignored)
- Never commit session files to version control
- Always use DRY_RUN=true for testing
- Review all messages before setting DRY_RUN=false
- Audit logs regularly for unauthorized sends

## Silver Tier Complete ✅

All requirements met:
- ✅ MCP server implemented with Playwright
- ✅ send_whatsapp_message tool available
- ✅ Dry-run mode enabled by default
- ✅ Error handling with retry logic
- ✅ Dependencies installed
- ✅ Registered in .claude.json
- ✅ send-approved-whatsapp skill documented
- ✅ Safety checks for sensitive content
- ✅ Logging and audit trail
- ✅ Dashboard integration
