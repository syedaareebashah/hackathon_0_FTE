# WhatsApp Integration - Quick Start

## Installation (5 minutes)

```bash
# 1. Install Python dependencies
pip install playwright
playwright install chromium

# 2. Install Node.js dependencies
cd mcp/whatsapp-mcp
npm install
cd ../..

# 3. Register MCP with Claude
claude mcp add whatsapp-mcp -- node ./mcp/whatsapp-mcp/index.js
```

## First Run

```bash
# Start watcher (will open browser for QR code)
python whatsapp_watcher.py

# Scan QR code with WhatsApp on your phone
# Session will be saved for future runs
```

## Test Flow

1. **Send test message** to yourself: "urgent invoice"
2. **Check** `/Needs_Action/` for new file
3. **Process**: Tell Claude "Use process-whatsapp-message skill"
4. **Review** draft in `/Pending_Approval/`
5. **Approve**: Move file to `/Approved/`
6. **Send**: Tell Claude "Use send-approved-whatsapp skill"
7. **Verify** message sent in WhatsApp

## Files Created

- `whatsapp_watcher.py` - Main watcher script
- `Agent_Skills/process-whatsapp-message/SKILL.md` - Processing skill
- `Agent_Skills/send-approved-whatsapp/SKILL.md` - Sending skill
- `mcp/whatsapp-mcp/` - MCP server for WhatsApp automation
- `WHATSAPP_SETUP.md` - Full documentation

## Security

- Session stored in `secure/whatsapp_session/` (gitignored)
- No auto-send for payments > $100
- All messages require approval workflow
- Complete audit trail in `/Logs/`

See `WHATSAPP_SETUP.md` for full documentation.
