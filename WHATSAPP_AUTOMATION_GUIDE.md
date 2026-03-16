# WhatsApp Automation - Complete Setup Guide

## Overview

The WhatsApp automation system has 2 components that work together:

1. **whatsapp_watcher.py** - Detects incoming messages from WhatsApp Web
2. **whatsapp_automation_loop.py** - Processes messages and sends replies

## Quick Start

### Option 1: Run Both Scripts (Recommended)

**Windows:**
```bash
start_whatsapp_automation.bat
```

**Linux/Mac:**
```bash
./start_whatsapp_automation.sh
```

This starts both scripts in separate terminal windows.

### Option 2: Run Manually

**Terminal 1 - Message Detection:**
```bash
python whatsapp_watcher.py
```

**Terminal 2 - Message Processing:**
```bash
python whatsapp_automation_loop.py
```

## How It Works

### Step 1: Incoming Message Detection
```
WhatsApp Web → whatsapp_watcher.py → /Needs_Action/WHATSAPP_*.md
```

- Monitors WhatsApp Web every 30 seconds
- Detects messages with priority keywords
- Creates files in `/Needs_Action/`

### Step 2: Automatic Processing
```
/Needs_Action/ → whatsapp_automation_loop.py → /Pending_Approval/
```

- Scans `/Needs_Action/` every 30 seconds
- Analyzes message content
- Drafts appropriate reply
- Creates approval file in `/Pending_Approval/`
- Moves original to `/Done/`

### Step 3: Manual Approval
```
Human reviews /Pending_Approval/WHATSAPP_ACTION_*.md
Edits reply if needed
Moves file to /Approved/
```

### Step 4: Automatic Sending
```
/Approved/ → whatsapp_automation_loop.py → WhatsApp MCP → Sent!
```

- Detects approved files
- Checks for sensitive content
- Sends via WhatsApp MCP
- Logs result
- Moves to `/Done/` or `/Rejected/`

## Complete Workflow Example

**1. Someone sends you a WhatsApp message:**
```
"Hi, can you send me the invoice for last month?"
```

**2. Watcher detects it (contains "invoice"):**
```
Creates: /Needs_Action/WHATSAPP_2026-02-22_20-30-00.md
```

**3. Automation loop processes it:**
```
Creates: /Pending_Approval/WHATSAPP_ACTION_2026-02-22_20-30-15.md
Drafted reply: "Thanks for your message! I'll prepare the invoice and send it to you shortly."
```

**4. You review and approve:**
```
Open: /Pending_Approval/WHATSAPP_ACTION_2026-02-22_20-30-15.md
Edit reply if needed
Move to: /Approved/
```

**5. Automation loop sends it:**
```
Detects file in /Approved/
Sends via WhatsApp MCP
Logs: /Logs/2026-02-22_whatsapp_sent.log
Moves to: /Done/
```

**6. Message delivered!**

## Configuration

### Environment Variables

Set in `.claude.json`:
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

**DRY_RUN modes:**
- `"true"` - Safe mode, logs actions without sending (DEFAULT)
- `"false"` - Production mode, actually sends messages

### Automation Loop Options

```bash
# Default: Check every 30 seconds
python whatsapp_automation_loop.py

# Custom interval: Check every 10 seconds
python whatsapp_automation_loop.py --interval 10

# Dry run: Test without file operations
python whatsapp_automation_loop.py --dry-run

# Run once: Process current files and exit
python whatsapp_automation_loop.py --once
```

## Safety Features

### Automatic Blocking

Messages are NOT auto-sent if they contain:
- Payment amounts > $100
- Keywords: password, credential, account number, SSN
- Banking details
- Legal/contract language

These are moved to `/Pending_Review/` for manual verification.

### Rate Limiting

- 2-second delay between sends
- Maximum 20 messages per minute
- Prevents spam/abuse

### Logging

All actions logged to:
- `/Logs/YYYY-MM-DD_whatsapp_automation.log` - Processing log
- `/Logs/YYYY-MM-DD_whatsapp_sent.log` - Send log
- `/Logs/YYYY-MM-DD_whatsapp_watcher.log` - Detection log

## Folder Structure

```
/Needs_Action/          ← Incoming messages (from watcher)
/Pending_Approval/      ← Drafted replies awaiting approval
/Approved/              ← Approved messages ready to send
/Done/                  ← Completed/sent messages
/Rejected/              ← Failed sends
/Pending_Review/        ← Blocked sensitive content
/Plans/                 ← Action plans
/Logs/                  ← All logs
```

## Monitoring

### Check Status

```bash
# View automation log (live)
tail -f Logs/$(date +%Y-%m-%d)_whatsapp_automation.log

# View sent messages log
tail -f Logs/$(date +%Y-%m-%d)_whatsapp_sent.log

# Check state
cat Temp/whatsapp_automation_state.json
```

### Statistics

The automation tracks:
- Total messages processed
- Total messages sent
- Total errors
- Last updated timestamp

View in: `Temp/whatsapp_automation_state.json`

## Troubleshooting

### Issue: No messages detected

**Check:**
1. Is `whatsapp_watcher.py` running?
2. Is WhatsApp Web authenticated?
3. Do messages contain priority keywords?

**Solution:**
```bash
# Restart watcher
python whatsapp_watcher.py
```

### Issue: Messages not being processed

**Check:**
1. Is `whatsapp_automation_loop.py` running?
2. Are files in `/Needs_Action/`?
3. Check logs for errors

**Solution:**
```bash
# Check logs
cat Logs/$(date +%Y-%m-%d)_whatsapp_automation.log

# Restart automation
python whatsapp_automation_loop.py
```

### Issue: Messages not sending

**Check:**
1. Is file in `/Approved/` folder?
2. Is DRY_RUN enabled?
3. Is WhatsApp MCP server running?
4. Is content flagged as sensitive?

**Solution:**
```bash
# Check DRY_RUN setting
cat .claude.json | grep DRY_RUN

# Check for sensitive content blocks
ls Pending_Review/
```

### Issue: Automation stopped

**Restart both scripts:**
```bash
# Windows
start_whatsapp_automation.bat

# Linux/Mac
./start_whatsapp_automation.sh
```

## Testing

### Test 1: Dry Run Mode

```bash
# Start automation in dry run
python whatsapp_automation_loop.py --dry-run --once

# Create test file
echo "---
type: whatsapp
from: Test Contact
received: 2026-02-22T20:00:00.000Z
priority: high
---

## Message Content
Test message for automation" > Needs_Action/WHATSAPP_TEST.md

# Run once
python whatsapp_automation_loop.py --once

# Check results
ls Pending_Approval/
```

### Test 2: Full Workflow

1. Start both scripts
2. Send yourself a WhatsApp message with "invoice" keyword
3. Wait 30 seconds for detection
4. Check `/Needs_Action/` for new file
5. Wait 30 seconds for processing
6. Check `/Pending_Approval/` for draft
7. Review and move to `/Approved/`
8. Wait 30 seconds for sending
9. Check WhatsApp for sent message

## Production Deployment

### Step 1: Test Thoroughly

```bash
# Test with DRY_RUN=true for at least 24 hours
# Monitor logs for any issues
# Verify all workflows work correctly
```

### Step 2: Enable Real Sending

Edit `.claude.json`:
```json
"DRY_RUN": "false"
```

### Step 3: Monitor Closely

```bash
# Watch logs in real-time
tail -f Logs/$(date +%Y-%m-%d)_whatsapp_automation.log
tail -f Logs/$(date +%Y-%m-%d)_whatsapp_sent.log
```

### Step 4: Set Up Alerts (Optional)

Create monitoring script to alert on errors:
```bash
# Check for errors every 5 minutes
*/5 * * * * grep ERROR Logs/$(date +%Y-%m-%d)_whatsapp_automation.log && echo "WhatsApp automation error detected"
```

## Best Practices

1. **Always review drafts** before approving
2. **Keep DRY_RUN=true** until fully tested
3. **Monitor logs daily** for issues
4. **Backup `/Done/` folder** regularly for audit trail
5. **Review `/Pending_Review/`** for blocked sensitive content
6. **Test with yourself first** before using with clients
7. **Keep WhatsApp Web session active** (don't log out)

## Stopping the Automation

```bash
# Press Ctrl+C in both terminal windows
# Or kill the processes:
pkill -f whatsapp_watcher.py
pkill -f whatsapp_automation_loop.py
```

## Next Steps

1. ✅ Start both scripts
2. ✅ Test with dry run mode
3. ✅ Send test message to yourself
4. ✅ Verify full workflow
5. ✅ Monitor logs for 24 hours
6. ✅ Enable real sending when confident
7. ✅ Set up monitoring/alerts

## Support

If issues persist:
1. Check all logs in `/Logs/`
2. Verify WhatsApp Web is authenticated
3. Ensure MCP server is registered
4. Review state files in `/Temp/`
5. Test with `--dry-run` and `--once` flags
