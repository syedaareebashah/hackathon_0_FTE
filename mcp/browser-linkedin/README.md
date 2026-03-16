# LinkedIn Browser MCP Server

Model Context Protocol (MCP) server for LinkedIn browser automation. Enables AI agents to draft and post content to LinkedIn with manual approval workflow.

## Features

- ✅ Draft LinkedIn posts via browser automation
- ✅ Persistent session management (stay logged in)
- ✅ DRY_RUN mode for safe testing
- ✅ Manual approval workflow
- ✅ Character count validation (100-3000 chars)
- ✅ Session persistence across restarts

## Installation

### 1. Install Dependencies

```bash
cd mcp/browser-linkedin
npm install
```

This will install:
- `playwright` - Browser automation
- `@modelcontextprotocol/sdk` - MCP protocol implementation
- `zod` - Input validation

### 2. Install Browser

```bash
npx playwright install chromium
```

### 3. Authenticate with LinkedIn

Run the login helper to save your LinkedIn session:

```bash
node login.js
```

**Instructions:**
1. Browser window will open to LinkedIn login page
2. Log in with your credentials
3. Complete any 2FA/verification
4. Wait until you see your LinkedIn feed
5. Press ENTER in the terminal to save the session

Your session will be saved to `../../secure/linkedin_session/context/state.json`

### 4. Test the Server

```bash
node test.js
```

This validates:
- Post content length
- Playwright installation
- DRY_RUN simulation

### 5. Register with Claude Code

Add to your Claude Code MCP configuration:

```bash
claude mcp add browser-linkedin -- node C:/Users/mehre/Desktop/AI_Employee_Vault/mcp/browser-linkedin/index.js
```

Or manually edit your Claude config file to add:

```json
{
  "mcpServers": {
    "browser-linkedin": {
      "command": "node",
      "args": ["C:/Users/mehre/Desktop/AI_Employee_Vault/mcp/browser-linkedin/index.js"],
      "env": {
        "DRY_RUN": "true"
      }
    }
  }
}
```

## Usage

### Tool: draft_linkedin_post

Drafts or posts content to LinkedIn.

**Parameters:**
- `text` (string, required): Post content (100-3000 characters)
- `dry_run` (boolean, optional): If true, only preview without posting (default: true)
- `schedule_time` (string, optional): ISO timestamp for scheduled posting (not implemented yet)

**Example (DRY_RUN mode):**

```javascript
{
  "text": "Your LinkedIn post content here...",
  "dry_run": true
}
```

**Response:**
```json
{
  "success": true,
  "dry_run": true,
  "message": "DRY_RUN: Post content validated.",
  "character_count": 250
}
```

**Example (Live posting):**

```javascript
{
  "text": "Your LinkedIn post content here...",
  "dry_run": false
}
```

**Response:**
```json
{
  "success": true,
  "draft_created": true,
  "posted": false,
  "message": "Draft created successfully. Manual review required.",
  "next_steps": [
    "Review the post in the browser window",
    "Click Post button to publish",
    "Or close the dialog to cancel"
  ]
}
```

## Safety Features

### 1. DRY_RUN Default
By default, `DRY_RUN=true` is set in the environment. This means:
- No actual browser actions are taken
- Post content is validated and logged only
- Safe for testing and development

To enable live posting, set `DRY_RUN=false` in your MCP configuration.

### 2. Manual Approval
Even with `dry_run=false`, the server:
- Opens the post composer
- Fills in the content
- **PAUSES** for manual review
- Requires you to click "Post" button manually

This ensures you always have final approval before posting.

### 3. Session Persistence
Your LinkedIn session is saved locally and reused across restarts. You only need to log in once (unless the session expires).

### 4. Character Validation
Posts must be:
- Minimum: 100 characters
- Maximum: 3000 characters

## Error Handling

### Not Logged In
```json
{
  "success": false,
  "error": "not_logged_in",
  "message": "LinkedIn session expired. Run: node mcp/browser-linkedin/login.js"
}
```

**Solution:** Run `node login.js` to re-authenticate.

### Post Too Short/Long
```json
{
  "success": false,
  "error": "Validation error",
  "message": "Post must be between 100-3000 characters"
}
```

**Solution:** Adjust post content length.

### Browser Error
```json
{
  "success": false,
  "error": "Could not find post button",
  "message": "Failed to draft LinkedIn post"
}
```

**Solution:** LinkedIn UI may have changed. Check browser window for issues.

## File Structure

```
mcp/browser-linkedin/
├── index.js           # Main MCP server
├── login.js           # Authentication helper
├── test.js            # Test script
├── package.json       # Dependencies
└── README.md          # This file

../../secure/linkedin_session/
└── context/
    └── state.json     # Saved LinkedIn session (auto-generated)
```

## Environment Variables

Set in your MCP configuration or system environment:

- `DRY_RUN` (default: `true`) - Enable/disable dry run mode
- `SESSION_DIR` (default: `../../secure/linkedin_session`) - Session storage path

## Workflow Integration

### With AI Employee Vault

1. **post-linkedin skill** generates post content
2. Creates approval file in `/Pending_Approval/LINKEDIN_POST_{timestamp}.md`
3. User reviews and moves to `/Approved`
4. **send-approved-linkedin-post skill** calls this MCP server
5. Browser opens with draft ready for final review
6. User clicks "Post" to publish
7. File moved to `/Done`, Dashboard updated

## Troubleshooting

### Session Expired
If you get "not_logged_in" errors:
```bash
node login.js
```

### Browser Not Opening
Check Playwright installation:
```bash
npx playwright install chromium
```

### MCP Server Not Responding
Check Claude Code logs:
```bash
claude mcp logs browser-linkedin
```

### Post Button Not Found
LinkedIn UI may have changed. The server tries multiple selectors:
- `button[aria-label*="Start a post"]`
- `button:has-text("Start a post")`
- `.share-box-feed-entry__trigger`

If all fail, LinkedIn may have updated their UI. Manual posting required.

## Security Notes

- ✅ Session stored locally in `secure/` directory
- ✅ No credentials stored in code
- ✅ Browser runs in visible mode (not headless) for transparency
- ✅ Manual approval required for all posts
- ⚠️ Add `secure/` to `.gitignore` to avoid committing session data

## Limitations

- ❌ Scheduled posting not implemented yet
- ❌ Image upload not supported yet
- ❌ LinkedIn articles (long-form) not supported
- ❌ Engagement tracking not implemented
- ❌ Auto-reply to comments not supported

## Future Enhancements

- [ ] Scheduled posting support
- [ ] Image/media upload
- [ ] LinkedIn article creation
- [ ] Engagement metrics tracking
- [ ] Comment auto-reply
- [ ] Multi-account support
- [ ] Post analytics dashboard

## License

MIT

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review Claude Code MCP documentation
3. Test with `node test.js` to validate setup
