---
name: send-approved-whatsapp
description: Use this skill only when files appear in /Approved folder with type: whatsapp_send. Read file content, extract to_chat and message text. Invoke whatsapp-mcp 'send_whatsapp_message' tool. On success - log to /Logs, move approval file to /Done, update Dashboard. On fail - move to /Rejected, log error. Always check DRY_RUN env var first. Never auto-send sensitive content (payments > $100, credentials, legal matters).
---

# Send Approved WhatsApp Skill

## Purpose
This skill handles the sending of WhatsApp messages that have been approved by moving them from the `/Approved` folder. It uses the whatsapp-MCP to actually send the messages via WhatsApp Web.

## Prerequisites
- WhatsApp approval file exists in `/Approved` folder
- File has proper metadata: `type: whatsapp_send`
- whatsapp-mcp server is running and configured
- WhatsApp Web session is authenticated
- DRY_RUN environment variable is checked before sending

## Process Flow

1. **Scan Approved Folder**: Look for files in `/Approved/` with `type: whatsapp_send`
2. **Parse Message Data**: Extract recipient chat name/number and message text
3. **Check Environment**: Verify DRY_RUN setting
4. **Safety Validation**: Check for sensitive content that shouldn't be auto-sent
5. **Invoke MCP**: Call whatsapp-mcp `send_whatsapp_message` tool
6. **Handle Result**: Move file based on success/failure, update logs
7. **Update Dashboard**: Record the action in Dashboard.md

## File Format Expectations

Approved WhatsApp files should contain:
```yaml
---
type: whatsapp_send
to_chat: Contact Name or +1234567890
from_file: /Needs_Action/WHATSAPP_{id}.md
priority: high
created: 2026-02-17T10:30:00.000Z
requires_approval: true
approval_date: 2026-02-17T11:00:00.000Z
approver: human_approver_name
---

## Drafted Reply

[Message text to send]

## Original Message

[Original message for context]
```

## MCP Tool Mapping

Tool: `send_whatsapp_message`

Parameters:
- `to_chat`: Contact name or phone number (as it appears in WhatsApp)
- `text`: Message text to send
- `dry_run`: Boolean flag for testing (optional)

## DRY_RUN Handling

Always check `process.env.DRY_RUN`:
- If `true`: Log the intended action but don't actually send
- If `false`: Proceed with actual WhatsApp sending via MCP
- Log whether it was a dry run or real send

Example:
```javascript
if (process.env.DRY_RUN === 'true') {
  console.log('[DRY RUN] Would send WhatsApp message to:', to_chat);
  console.log('[DRY RUN] Message:', text);
  return { success: true, dry_run: true };
}
```

## Safety Checks

### Content Validation (CRITICAL)
Before sending, check message content for:

**Auto-Block (Never Send Without Human Confirmation):**
- Payment amounts > $100
- Account credentials or passwords
- Legal/contractual language
- Sensitive business information
- Banking details
- Social security numbers or IDs

**Flag for Review:**
- Payment amounts $50-$100
- New recipient (first time contact)
- Unusual request patterns
- Messages outside business hours

If any auto-block condition is met:
1. Move file to `/Pending_Review/` instead of sending
2. Log the block reason
3. Notify in Dashboard that human review is required

### Rate Limiting
- Implement 2-second delay between sends
- Maximum 20 messages per minute
- Prevent spam/abuse

### Recipient Validation
- Verify chat name/number format
- Check if contact exists in WhatsApp
- Log if recipient not found

## Success Path

On successful MCP call:
1. Log success to `/Logs/YYYY-MM-DD_whatsapp_sent.log`
2. Move approval file from `/Approved/` to `/Done/`
3. Update Dashboard.md with sent message record
4. Log activity to console

Log Entry:
```
TIMESTAMP - SUCCESS - WhatsApp message sent
  To: Contact Name
  Message Length: 150 characters
  Dry Run: false
  MCP Result: {result_details}
```

## Failure Path

On MCP call failure:
1. Log error to `/Logs/YYYY-MM-DD_whatsapp_errors.log`
2. Move approval file from `/Approved/` to `/Rejected/`
3. Include error details in rejection log
4. Update Dashboard.md with error record
5. Log error to console

Log Entry:
```
TIMESTAMP - ERROR - WhatsApp send failed
  To: Contact Name
  Error: error_message
  File: /Approved/WHATSAPP_ACTION_{id}.md
  Retry Possible: true/false
```

## Error Handling

### MCP Connection Issues
- Retry connection up to 3 times with 5-second delays
- If MCP unavailable, move file to `/Pending_Retry/`
- Log connection error details
- Schedule retry after delay

### WhatsApp Web Session Expired
- Detect session expiration error
- Log that re-authentication is needed
- Move file to `/Pending_Retry/`
- Alert that whatsapp_watcher.py needs to be restarted

### Recipient Not Found
- Log recipient not found error
- Move to `/Errors/` with details
- Suggest checking contact name/number format
- Continue processing other files

### Invalid File Format
- If YAML frontmatter is malformed
- Move to `/Errors/` with error details
- Continue processing other files

### Missing Required Fields
- Check for required fields: to_chat, message text
- If missing, move to `/Errors/` with details
- Continue processing other files

## MCP Integration

### Tool Call Example
```javascript
const result = await mcp.call_tool('send_whatsapp_message', {
  to_chat: 'Contact Name',
  text: 'Your message here',
  dry_run: process.env.DRY_RUN === 'true'
});
```

### Expected Response
```json
{
  "success": true,
  "message": "Message sent successfully",
  "timestamp": "2026-02-17T11:00:00.000Z",
  "dry_run": false
}
```

### Error Response
```json
{
  "success": false,
  "error": "Session expired",
  "retry_possible": true
}
```

## Dashboard Updates

Add entry to Dashboard.md:
- Timestamp of send
- Recipient name/number
- Message preview (first 50 chars)
- Result (Success/Failed)
- Dry run status
- Any special notes or flags

## Logging Details

### Daily Log File
Create/append to: `/Logs/YYYY-MM-DD_whatsapp_sent.log`

Format:
```
[2026-02-17T11:00:00.000Z] [SUCCESS] WhatsApp sent to Contact Name
  Message: "Thanks for reaching out! Invoice bhej..."
  Dry Run: false
  File: /Approved/WHATSAPP_ACTION_20260217_110000.md

[2026-02-17T11:05:00.000Z] [ERROR] WhatsApp send failed to Another Contact
  Error: Recipient not found
  File: /Approved/WHATSAPP_ACTION_20260217_110500.md
```

## Security Considerations

### Never Auto-Send
- Payment confirmations > $100
- Banking/financial details
- Personal identification information
- Legal documents or contracts
- Credentials or passwords

### Always Log
- Every send attempt (success or failure)
- Recipient information
- Message content (truncated if sensitive)
- Timestamp and result

### Audit Trail
- Maintain complete history in `/Done/`
- Never delete sent message records
- Include approver information
- Track all retries and failures
