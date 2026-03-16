# LinkedIn Auto-Posting - Quick Start

Fast setup guide for the LinkedIn auto-posting feature.

## 5-Minute Setup

### 1. Install Dependencies (2 min)
```bash
cd mcp/browser-linkedin
npm install
npx playwright install chromium
```

### 2. Login to LinkedIn (1 min)
```bash
node login.js
# Follow prompts, press ENTER when logged in
```

### 3. Test Setup (1 min)
```bash
node test.js
# Should show all tests passing
```

### 4. Register MCP Server (1 min)
```bash
claude mcp add browser-linkedin -- node C:/Users/mehre/Desktop/AI_Employee_Vault/mcp/browser-linkedin/index.js
```

### 5. Restart Claude Code
Close and reopen Claude Code to load the MCP server.

## First Post Test

### Generate Post
Tell Claude:
```
"Generate a LinkedIn post about our email automation system"
```

### Review & Approve
1. Check `/Pending_Approval/LINKEDIN_POST_*.md`
2. Edit if needed
3. Move to `/Approved/`

### Publish
Tell Claude:
```
"Publish approved LinkedIn posts"
```

Browser opens → Review → Click "Post" → Done!

## Safety Mode

Default: `DRY_RUN=true` (safe testing mode)
- No actual posting
- Just validates content

To enable live posting:
- Edit MCP config: `DRY_RUN=false`
- Restart Claude Code

## Common Commands

```bash
# Re-login if session expires
cd mcp/browser-linkedin && node login.js

# Test the setup
cd mcp/browser-linkedin && node test.js

# Check MCP server status
claude mcp list

# View MCP logs
claude mcp logs browser-linkedin
```

## Workflow Summary

```
Business Goal → Generate Post → Pending_Approval
                                      ↓
                                  Review & Edit
                                      ↓
                                   Approved
                                      ↓
                              Browser Opens Draft
                                      ↓
                            Click "Post" Button
                                      ↓
                              Posted to LinkedIn
```

## Need Help?

See full documentation: `LINKEDIN_SETUP.md`
