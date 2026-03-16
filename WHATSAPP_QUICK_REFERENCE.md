# WhatsApp Automation - Quick Reference

## Start the System

**Windows:**
```bash
start_whatsapp_automation.bat
```

**Linux/Mac:**
```bash
./start_whatsapp_automation.sh
```

**Manual:**
```bash
# Terminal 1
python whatsapp_watcher.py

# Terminal 2
python whatsapp_automation_loop.py
```

## Test the System

```bash
# Create test files
python test_whatsapp_automation.py

# Run automation once (dry run)
python whatsapp_automation_loop.py --once --dry-run

# Check results
ls Pending_Approval/
ls Done/
```

## Common Commands

```bash
# View live logs
tail -f Logs/$(date +%Y-%m-%d)_whatsapp_automation.log

# Run with custom interval (10 seconds)
python whatsapp_automation_loop.py --interval 10

# Run once and exit
python whatsapp_automation_loop.py --once

# Dry run mode (no file operations)
python whatsapp_automation_loop.py --dry-run
```

## Workflow

```
1. Incoming Message
   WhatsApp → whatsapp_watcher.py → /Needs_Action/

2. Auto-Process
   /Needs_Action/ → automation_loop → /Pending_Approval/

3. Manual Approval
   Review /Pending_Approval/ → Move to /Approved/

4. Auto-Send
   /Approved/ → automation_loop → WhatsApp MCP → Sent!
```

## Folder Locations

```
/Needs_Action/       ← New messages
/Pending_Approval/   ← Drafts awaiting review
/Approved/           ← Ready to send
/Done/               ← Completed
/Rejected/           ← Failed
/Pending_Review/     ← Blocked (sensitive)
/Logs/               ← All logs
```

## Safety Settings

**DRY_RUN Mode** (in `.claude.json`):
- `"true"` = Safe mode, no actual sending (DEFAULT)
- `"false"` = Production mode, actually sends

**Auto-Blocked Content:**
- Payments > $100
- Passwords/credentials
- Banking details
- Legal/contract language

## Troubleshooting

**No messages detected?**
```bash
# Check if watcher is running
ps aux | grep whatsapp_watcher

# Restart watcher
python whatsapp_watcher.py
```

**Messages not processing?**
```bash
# Check automation log
cat Logs/$(date +%Y-%m-%d)_whatsapp_automation.log

# Run once to test
python whatsapp_automation_loop.py --once
```

**Messages not sending?**
```bash
# Check DRY_RUN setting
cat .claude.json | grep DRY_RUN

# Check if file is in Approved/
ls Approved/

# Check for sensitive content blocks
ls Pending_Review/
```

## Stop the System

```bash
# Press Ctrl+C in both terminals
# Or:
pkill -f whatsapp_watcher.py
pkill -f whatsapp_automation_loop.py
```

## Key Files

- `whatsapp_watcher.py` - Detects incoming messages
- `whatsapp_automation_loop.py` - Processes and sends
- `WHATSAPP_AUTOMATION_GUIDE.md` - Full documentation
- `WHATSAPP_MCP_COMPLETE.md` - MCP setup guide
- `test_whatsapp_automation.py` - Testing utility

## Next Steps

1. ✅ Test with dry run: `python test_whatsapp_automation.py`
2. ✅ Start system: `start_whatsapp_automation.bat`
3. ✅ Send test message to yourself
4. ✅ Verify workflow works
5. ✅ Monitor for 24 hours
6. ✅ Enable real sending when ready

## Support

Check logs first:
```bash
ls -lt Logs/ | head -5
cat Logs/$(date +%Y-%m-%d)_whatsapp_automation.log
```
