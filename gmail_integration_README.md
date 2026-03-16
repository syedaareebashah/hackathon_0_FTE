# SILVER Tier - Gmail Integration

This implements the Gmail integration for the Personal AI Employee vault with the following components:

## Components Created

1. **gmail_watcher.py** - Monitors Gmail for important emails
2. **triage-email skill** - Processes email notifications and creates action plans
3. **email-mcp** - Node.js MCP server for sending emails
4. **send-approved-email skill** - Handles approved email sending

## Setup Instructions

### 1. Gmail API Setup
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable Gmail API
4. Create credentials (Desktop application)
5. Download credentials.json and save to `secure/credentials.json`

### 2. Dependencies Installation

For Python:
```bash
pip install --upgrade google-api-python-client google-auth-httplib2 google-auth-oauthlib google-auth html2text
```

For Node.js:
```bash
cd mcp/email-mcp
npm install
```

### 3. Environment Variables
Make sure `.env` file has:
```
GMAIL_CREDENTIALS_PATH=secure/credentials.json
DRY_RUN=true  # Set to 'false' for actual sends
```

### 4. Running the System

1. Start the Gmail watcher:
```bash
python gmail_watcher.py
```

2. Or run in background:
```bash
python gmail_watcher.py &
```

3. Register the MCP server:
```bash
claude mcp add --scope user email -- node ./mcp/email-mcp/index.js
```

## Security Features

- All credentials stored in `secure/` directory (gitignored)
- DRY_RUN mode for testing without actual sends
- OAuth2 authentication with token refresh
- Processed email tracking to prevent duplicates

## File Structure

```
vault_root/
├── gmail_watcher.py          # Gmail monitoring script
├── secure/                   # Protected credentials directory
│   ├── credentials.json      # Gmail API credentials (not tracked)
│   ├── token.json           # OAuth token (not tracked)
│   └── processed_ids.json   # Tracked email IDs (not tracked)
├── triage-email/            # Triage email skill
│   └── SKILL.md
├── send-approved-email/     # Send approved email skill
│   └── SKILL.md
└── mcp/email-mcp/           # Email MCP server
    ├── index.js
    ├── package.json
    └── README.md
```

## Testing Flow

1. Send a test email to the monitored account
2. Watch for EMAIL_*.md file creation in Needs_Action/
3. Use triage-email skill to process the email
4. If approval needed, file goes to Pending_Approval/
5. Move to Approved/ to send via MCP
6. Use send-approved-email skill to complete sending