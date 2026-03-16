---
name: send-approved-email
description: Use this skill only when files appear in /Approved folder with type: email_send or email_draft. Read file content, extract to/subject/body. Invoke email-mcp 'send_email' or 'draft_email' tool. On success: log to /Logs, move approval file to /Done, update Dashboard. On fail: move to /Rejected, log error. Always check DRY_RUN env var first.
---

# Send Approved Email Skill

## Purpose
This skill handles the sending of emails that have been approved by moving them from the `/Approved` folder. It uses the email-MCP to actually send the emails.

## Prerequisites
- Email approval file exists in `/Approved` folder
- File has proper metadata: `type: email_send` or `type: email_draft`
- DRY_RUN environment variable is checked before sending

## Process Flow

1. **Scan Approved Folder**: Look for files in `/Approved/` with email types
2. **Parse Email Data**: Extract recipient, subject, body, and other details
3. **Check Environment**: Verify DRY_RUN setting
4. **Invoke MCP**: Call appropriate email-MCP tool (send_email or draft_email)
5. **Handle Result**: Move file based on success/failure, update logs
6. **Update Dashboard**: Record the action in Dashboard.md

## File Format Expectations

Approved email files should contain:
```yaml
---
type: email_send    # or email_draft
to: recipient@email.com
subject: Email Subject
from: sender@email.com
approval_date: YYYY-MM-DDTHH:MM:SS.sssZ
approver: approver_name
original_file: path/to/original/email/file
---
Email body content goes here...
```

## MCP Tool Mapping

- `type: email_send` → `send_email` tool
- `type: email_draft` → `draft_email` tool

Parameters passed:
- `to`: Recipient email address
- `subject`: Email subject
- `body`: Email body content
- `attachment`: Optional attachment file path (if specified)

## DRY_RUN Handling

Always check `process.env.DRY_RUN`:
- If `true`: Log the intended action but don't actually send
- If `false`: Proceed with actual email sending via MCP
- Log whether it was a dry run or real send

## Success Path

On successful MCP call:
1. Log success to `/Logs/YYYY-MM-DD_email_sent.log`
2. Move approval file from `/Approved/` to `/Done/`
3. Update Dashboard.md with sent email record
4. Log activity to console

## Failure Path

On MCP call failure:
1. Log error to `/Logs/YYYY-MM-DD_email_errors.log`
2. Move approval file from `/Approved/` to `/Rejected/`
3. Include error details in rejection log
4. Update Dashboard.md with error record
5. Log error to console

## Error Handling

### MCP Connection Issues
- Retry connection up to 3 times
- If MCP unavailable, move file to `/Pending_Retry/`
- Schedule retry after delay

### Invalid File Format
- If YAML frontmatter is malformed
- Move to `/Errors/` with error details
- Continue processing other files

### Missing Required Fields
- Check for required fields: to, subject, body
- If missing, move to `/Errors/` with details
- Continue processing other files

## Logging Details

### Success Log Entry
```
TIMESTAMP - SUCCESS - Email sent
  To: recipient@example.com
  Subject: Email Subject
  Type: send/draft
  Dry Run: true/false
  MCP Result: {result_details}
```

### Error Log Entry
```
TIMESTAMP - ERROR - Email send failed
  To: recipient@example.com
  Subject: Email Subject
  Error: error_message
  File: /Approved/failed_file.md
```

## Dashboard Updates

Add entry to Dashboard.md:
- Timestamp of send
- Recipient
- Subject (truncated)
- Result (Success/Failed)
- Any special notes

## Safety Checks

### Duplicate Prevention
- Track sent message IDs to prevent duplicates
- Skip if message ID already exists in sent records

### Rate Limiting
- Implement minimal delays between sends
- Prevent overwhelming the email service

### Content Validation
- Basic validation of email addresses
- Check for spam/phishing indicators
- Verify content doesn't violate policies