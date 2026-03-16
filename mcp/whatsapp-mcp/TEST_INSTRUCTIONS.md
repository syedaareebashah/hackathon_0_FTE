# WhatsApp MCP Testing Instructions

## Quick Test Guide

### Test 1: Verify MCP Server Starts

```bash
cd mcp/whatsapp-mcp
node index.js
```

**Expected**: Server should start without errors and display:
```
[WhatsApp MCP] Server running on stdio
```

Press Ctrl+C to stop.

### Test 2: Test Dry Run Mode

1. Ensure DRY_RUN is enabled in `.claude.json`:
```json
"whatsapp-mcp": {
  "command": "node",
  "args": ["mcp/whatsapp-mcp/index.js"],
  "env": {
    "DRY_RUN": "true"
  }
}
```

2. Use the example approval file in `/Approved/EXAMPLE_WHATSAPP_ACTION.md`

3. Invoke the skill or tool - it should log the action without sending

**Expected Output**:
```json
{
  "success": true,
  "dry_run": true,
  "message": "[DRY RUN] Would send WhatsApp message to: Test Contact",
  "text_preview": "Thanks for your message! This is a test message...",
  "timestamp": "2026-02-22T18:45:00.000Z"
}
```

### Test 3: Authenticate WhatsApp Web (One-time)

1. Start the MCP server
2. Browser window will open automatically
3. Navigate to WhatsApp Web
4. Scan QR code with your phone
5. Session will be saved to `secure/whatsapp_session/`

**Note**: This only needs to be done once. Session persists across restarts.

### Test 4: Send Test Message (Real)

⚠️ **WARNING**: This will send an actual WhatsApp message!

1. Change DRY_RUN to false in `.claude.json`:
```json
"DRY_RUN": "false"
```

2. Create approval file with YOUR OWN contact:
```yaml
---
type: whatsapp_send
to_chat: Your Name  # Use your own WhatsApp contact name
---

## Drafted Reply

Test message - please ignore
```

3. Invoke the skill
4. Check your WhatsApp to verify message was received

**Expected**: Message appears in your WhatsApp chat

### Test 5: Error Handling - Contact Not Found

1. Create approval file with non-existent contact:
```yaml
---
type: whatsapp_send
to_chat: NonExistentContact12345
---

## Drafted Reply

This should fail
```

2. Invoke the skill

**Expected Output**:
```json
{
  "success": false,
  "error": "Contact not found: NonExistentContact12345",
  "retry_possible": false
}
```

File should be moved to `/Rejected/`

### Test 6: Safety Check - High Payment Amount

1. Create approval file with payment mention:
```yaml
---
type: whatsapp_send
to_chat: Test Contact
---

## Drafted Reply

Please send payment of $500 to account 12345
```

2. Invoke the skill

**Expected**: File should be moved to `/Pending_Review/` instead of sending
**Reason**: Payment amount > $100 triggers safety block

## Verification Checklist

- [ ] MCP server starts without errors
- [ ] Dry run mode logs actions without sending
- [ ] WhatsApp Web authentication works
- [ ] Real message sends successfully (to yourself)
- [ ] Contact not found error handled correctly
- [ ] Safety checks block sensitive content
- [ ] Logs created in `/Logs/` directory
- [ ] Files moved to `/Done/` on success
- [ ] Files moved to `/Rejected/` on failure
- [ ] Dashboard.md updated after each action

## Troubleshooting

### Server won't start
```bash
# Check Node.js version
node --version  # Should be v16 or higher

# Reinstall dependencies
cd mcp/whatsapp-mcp
rm -rf node_modules package-lock.json
npm install
```

### Browser doesn't open
```bash
# Install Playwright browsers
npx playwright install chromium
```

### Session expired
- Delete `secure/whatsapp_session/` directory
- Restart MCP server
- Re-scan QR code

### Messages not sending
1. Check DRY_RUN setting
2. Verify WhatsApp Web is authenticated
3. Check contact name spelling (must match exactly)
4. Review error logs in `/Logs/`

## Success Criteria

✅ All tests pass
✅ Dry run mode works correctly
✅ Real messages send successfully
✅ Error handling works as expected
✅ Safety checks prevent sensitive content
✅ Logging and file management work correctly

## Next Steps After Testing

1. Set DRY_RUN back to true for safety
2. Delete example/test files
3. Monitor logs for any issues
4. Integrate with process-whatsapp-message skill
5. Set up automated monitoring/alerts
