# WhatsApp Integration Setup Guide

## Overview
This guide covers the complete WhatsApp watcher and processing system for the AI Employee Vault. The system monitors WhatsApp Web for urgent messages, creates action items, and enables automated responses through an approval workflow.

## Components

1. **whatsapp_watcher.py** - Monitors WhatsApp Web for urgent messages
2. **process-whatsapp-message** - Agent skill to analyze and draft replies
3. **send-approved-whatsapp** - Agent skill to send approved messages
4. **whatsapp-mcp** - MCP server for WhatsApp Web automation

## Installation

### Step 1: Install Python Dependencies

```bash
pip install playwright
playwright install chromium
```

### Step 2: Install Node.js Dependencies for MCP

```bash
cd mcp/whatsapp-mcp
npm install
```

### Step 3: Register WhatsApp MCP with Claude

```bash
claude mcp add whatsapp-mcp -- node ./mcp/whatsapp-mcp/index.js
```

Or manually add to your Claude config:
```json
{
  "mcpServers": {
    "whatsapp-mcp": {
      "command": "node",
      "args": ["./mcp/whatsapp-mcp/index.js"],
      "cwd": "C:\\Users\\mehre\\Desktop\\AI_Employee_Vault\\mcp\\whatsapp-mcp"
    }
  }
}
```

## First-Time Setup

### Authenticate WhatsApp Web

1. Run the watcher for the first time:
```bash
python whatsapp_watcher.py
```

2. A browser window will open showing WhatsApp Web
3. Scan the QR code with your phone (WhatsApp > Settings > Linked Devices)
4. Once authenticated, the session is saved to `secure/whatsapp_session/`
5. Future runs will use the saved session (no QR code needed)

### Run in Background

After initial authentication:
```bash
# Windows
python whatsapp_watcher.py &

# Or use a process manager
start /B python whatsapp_watcher.py
```

## How It Works

### 1. Message Detection (whatsapp_watcher.py)

The watcher polls WhatsApp Web every 30 seconds looking for unread messages containing urgent keywords:
- urgent
- asap
- invoice
- payment
- help
- urgent payment

When found, it creates a file in `/Needs_Action/`:

```markdown
---
type: whatsapp
from: Contact Name
received: 2026-02-17T10:30:00.000Z
priority: high
status: pending
---

## Message Content

[Original message text]

## Suggested Actions

- [ ] Reply
- [ ] Flag
```

### 2. Message Processing (process-whatsapp-message skill)

When you invoke this skill on a `WHATSAPP_*.md` file:

1. Analyzes the message content and sender
2. Determines priority based on keywords
3. Creates an action plan in `/Plans/`
4. Drafts a polite, professional reply following Company_Handbook.md tone
5. Creates approval file in `/Pending_Approval/` if reply needed
6. Moves original to `/Done/`
7. Updates Dashboard.md

**Reply Tone Examples:**

Urdu/English mix for Pakistani clients:
```
Salam! Thanks for reaching out. Invoice bhej raha hoon aap ko email par.
Payment details bhi included hain. Agar koi question ho to please let me know.
```

Professional English:
```
Hi! Thanks for contacting us. I understand this is urgent.
Let me look into this right away and get back to you within the hour.
```

### 3. Human Approval

Review the drafted reply in `/Pending_Approval/WHATSAPP_ACTION_{id}.md`:
- If approved: Move to `/Approved/`
- If rejected: Move to `/Rejected/`
- If needs editing: Edit the file, then move to `/Approved/`

### 4. Sending (send-approved-whatsapp skill)

When you invoke this skill on approved files:

1. Reads the message from `/Approved/`
2. Checks DRY_RUN environment variable
3. Validates content for safety (no auto-send of payments > $100)
4. Calls whatsapp-mcp to send via WhatsApp Web
5. Moves to `/Done/` on success or `/Rejected/` on failure
6. Logs everything to `/Logs/`
7. Updates Dashboard.md

## Test Flow

### Complete End-to-End Test

1. **Start the watcher:**
```bash
python whatsapp_watcher.py
```

2. **Send yourself a test message:**
   - Open WhatsApp on your phone
   - Send a message to yourself or a test contact with: "urgent invoice needed"

3. **Watcher detects and creates file:**
   - Check `/Needs_Action/` for new `WHATSAPP_*.md` file
   - Check `/Logs/YYYY-MM-DD_whatsapp_watcher.log` for detection log

4. **Process the message:**
   - Use Claude with: "Use process-whatsapp-message skill on the WhatsApp file"
   - Check `/Plans/` for action plan
   - Check `/Pending_Approval/` for drafted reply

5. **Review and approve:**
   - Open the file in `/Pending_Approval/`
   - Review the drafted reply
   - Move to `/Approved/` if satisfied

6. **Send the reply:**
   - Use Claude with: "Use send-approved-whatsapp skill"
   - Check `/Logs/` for send confirmation
   - Check WhatsApp to verify message was sent
   - Check `/Done/` for completed files

## Configuration

### Keywords (whatsapp_watcher.py)

Edit these lines to customize:
```python
URGENT_KEYWORDS = ["urgent", "asap", "invoice", "payment", "help", "urgent payment"]
HIGH_PRIORITY_KEYWORDS = ["urgent", "payment", "urgent payment", "asap"]
```

### Polling Interval

Default is 30 seconds. To change:
```python
POLL_INTERVAL = 30  # seconds
```

### DRY_RUN Mode

To test without actually sending:
```bash
export DRY_RUN=true
python whatsapp_watcher.py
```

Or in the MCP call, it will default to dry_run: true for safety.

## Security

### Session Storage
- WhatsApp session stored in `secure/whatsapp_session/`
- Already added to `.gitignore`
- Never commit or sync this directory

### Auto-Send Restrictions

The system will **NEVER** auto-send messages containing:
- Payment amounts > $100
- Account credentials
- Banking details
- Legal/contractual language
- Personal identification information

These require manual approval and will be flagged.

### Approval Workflow

All messages go through:
1. Detection → `/Needs_Action/`
2. Processing → `/Pending_Approval/`
3. Human Review → Move to `/Approved/`
4. Sending → `/Done/`

## Logging

All activity is logged to `/Logs/`:
- `YYYY-MM-DD_whatsapp_watcher.log` - Watcher activity
- `YYYY-MM-DD_whatsapp_processed.log` - Message processing
- `YYYY-MM-DD_whatsapp_sent.log` - Sent messages
- `YYYY-MM-DD_whatsapp_errors.log` - Errors

## Troubleshooting

### QR Code Appears Every Time
- Session not being saved properly
- Check that `secure/whatsapp_session/` directory exists
- Ensure write permissions on the directory

### "Chat list not found" Error
- WhatsApp Web may have updated their UI
- Check selector: `div[data-testid="chat-list"]`
- May need to update selectors in code

### Messages Not Being Detected
- Check keywords match your messages
- Verify messages are actually unread
- Check logs for detection attempts

### MCP Connection Failed
- Ensure whatsapp-mcp is registered with Claude
- Check that Node.js dependencies are installed
- Verify the MCP server is running

### Session Expired
- WhatsApp Web sessions expire after inactivity
- Re-run `python whatsapp_watcher.py` to re-authenticate
- Scan QR code again

## Best Practices

1. **Keep watcher running:** Use a process manager or background process
2. **Monitor logs:** Regularly check `/Logs/` for issues
3. **Review drafts:** Always review drafted replies before approving
4. **Test with dry_run:** Test new configurations with DRY_RUN=true first
5. **Backup session:** Keep a backup of `secure/whatsapp_session/` after authentication

## Maintenance

### Daily
- Check `/Needs_Action/` for new messages
- Review `/Pending_Approval/` for drafts
- Monitor logs for errors

### Weekly
- Clean up `/Done/` folder (archive old files)
- Review Dashboard.md for patterns
- Update keywords if needed

### Monthly
- Update dependencies: `pip install --upgrade playwright`
- Update Node packages: `cd mcp/whatsapp-mcp && npm update`
- Review and optimize keyword list

## Support

If you encounter issues:
1. Check logs in `/Logs/`
2. Verify WhatsApp Web session is active
3. Test with DRY_RUN mode first
4. Check that all dependencies are installed
5. Ensure MCP server is properly registered
