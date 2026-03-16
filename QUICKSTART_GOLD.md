# Gold Tier Quickstart Guide

**Get your AI Employee running in 5 minutes!**

---

## Prerequisites

- Python 3.8+ installed
- Gmail account (for email integration)
- WhatsApp Web access (for WhatsApp integration)
- Claude CLI installed

---

## Quick Setup

### 1. Install Dependencies (1 minute)

```bash
pip install -r requirements.txt
```

### 2. Configure Gmail (2 minutes)

```bash
# Follow the setup guide
python test_gmail_setup.py

# This will:
# - Open browser for OAuth authentication
# - Save credentials to secure/gmail_token.json
# - Test connection
```

### 3. Configure WhatsApp (1 minute)

```bash
# First run - scan QR code
python whatsapp_watcher.py

# This will:
# - Open WhatsApp Web in browser
# - Show QR code to scan with your phone
# - Save session to secure/whatsapp_session/
```

### 4. Start Orchestrator (1 minute)

**Windows:**
```bash
start_orchestrator.bat
```

**Linux/Mac:**
```bash
python orchestrator.py
```

---

## What Happens Next?

The orchestrator will:
1. ✅ Start Gmail watcher (polls every 2 minutes)
2. ✅ Start WhatsApp watcher (polls every 30 seconds)
3. ✅ Start filesystem watcher (monitors /Inbox in real-time)
4. ✅ Monitor /Needs_Action folder for new items
5. ✅ Auto-trigger skills when items arrive
6. ✅ Schedule CEO briefing for Sunday 8 PM PKT

---

## Test the System

### Test Email Processing

1. Send yourself an important email
2. Wait 2 minutes for detection
3. Check `/Needs_Action` for `EMAIL_*.md`
4. Check `/Pending_Approval` for draft reply
5. Move to `/Approved` to send

### Test WhatsApp Processing

1. Send yourself a WhatsApp message with "urgent"
2. Wait 30 seconds for detection
3. Check `/Needs_Action` for `WHATSAPP_*.md`
4. Check `/Pending_Approval` for draft reply
5. Move to `/Approved` to send

### Test File Drop

1. Drop a file in `/Inbox`
2. Instant detection
3. Check `/Needs_Action` for `FILE_*.md`
4. Check `/Plans` for action plan

---

## Monitor Activity

### View Dashboard
```bash
cat Dashboard.md
```

### View Logs
```bash
# Orchestrator logs
tail -f Logs/2026-02-26_orchestrator.log

# Gmail watcher logs
tail -f Logs/2026-02-26_gmail_watcher.log

# WhatsApp watcher logs
tail -f Logs/2026-02-26_whatsapp_watcher.log
```

---

## Stop the System

**Windows:**
```bash
stop_orchestrator.bat
```

**Linux/Mac:**
```bash
# Press Ctrl+C in orchestrator terminal
```

---

## Folder Structure

```
AI_Employee_Vault/
├── Inbox/              ← Drop files here
├── Needs_Action/       ← Auto-populated by watchers
├── Pending_Approval/   ← Review and approve here
├── Approved/           ← Move approved items here
├── Done/               ← Completed items archive
├── Logs/               ← Daily log files
└── Dashboard.md        ← Real-time status
```

---

## Common Issues

### "Python not found"
```bash
# Install Python 3.8+
# Windows: https://www.python.org/downloads/
# Mac: brew install python3
# Linux: sudo apt install python3
```

### "Gmail authentication failed"
```bash
# Re-run setup
python test_gmail_setup.py

# Delete old token if needed
rm secure/gmail_token.json
```

### "WhatsApp session expired"
```bash
# Re-scan QR code
rm -rf secure/whatsapp_session/
python whatsapp_watcher.py
```

### "Orchestrator won't start"
```bash
# Check dependencies
pip install -r requirements.txt

# Check logs
cat Logs/$(date +%Y-%m-%d)_orchestrator.log
```

---

## Next Steps

1. **Configure MCP Servers** - See `.claude.json` for LinkedIn, Odoo integration
2. **Customize Skills** - Edit `.claude/skills/*/SKILL.md` files
3. **Set Business Goals** - Edit `Business_Goals.md`
4. **Configure Company Rules** - Edit `Company_Handbook.md`
5. **Schedule CEO Briefing** - Runs automatically every Sunday 8 PM PKT

---

## Full Documentation

- **Architecture:** See `README_gold.md`
- **Ralph Wiggum Loop:** See `README_RALPH_WIGGUM.md`
- **Gmail Setup:** See `gmail_integration_README.md`
- **WhatsApp Setup:** See `WHATSAPP_SETUP.md`
- **LinkedIn Setup:** See `LINKEDIN_SETUP.md`
- **CEO Briefing:** See `CEO_BRIEFING_DOCUMENTATION.md`

---

**🎉 You're all set! Your AI Employee is now running autonomously.**

Check `Dashboard.md` for real-time status updates.
