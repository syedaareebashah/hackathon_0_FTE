# LinkedIn Auto-Posting Setup Guide

Complete setup instructions for the LinkedIn auto-posting capability (Silver Tier feature).

## Overview

This feature enables your AI Employee to:
- Generate professional LinkedIn posts based on business goals and achievements
- Draft posts with proper formatting, hashtags, and CTAs
- Require manual approval before posting
- Use browser automation to post to LinkedIn
- Track posting activity in Dashboard

## Architecture

```
Business_Goals.md / Recent Activity
           ↓
    post-linkedin skill
           ↓
  Generate post content
           ↓
  /Pending_Approval/LINKEDIN_POST_{timestamp}.md
           ↓
    User reviews & moves to /Approved
           ↓
  send-approved-linkedin-post skill
           ↓
    browser-linkedin MCP server
           ↓
    Browser opens with draft
           ↓
    User clicks "Post" button
           ↓
    Posted to LinkedIn
```

## Setup Steps

### Step 1: Install MCP Server Dependencies

```bash
cd mcp/browser-linkedin
npm install
```

This installs:
- `playwright` - Browser automation framework
- `@modelcontextprotocol/sdk` - MCP protocol implementation
- `zod` - Input validation library

### Step 2: Install Browser

```bash
npx playwright install chromium
```

This downloads the Chromium browser used for automation.

### Step 3: Authenticate with LinkedIn

```bash
node login.js
```

**Follow the prompts:**
1. Browser window opens to LinkedIn login
2. Log in with your LinkedIn credentials
3. Complete 2FA/verification if prompted
4. Wait until you see your LinkedIn feed
5. Press ENTER in the terminal

Your session is saved to: `../../secure/linkedin_session/context/state.json`

### Step 4: Test the Setup

```bash
node test.js
```

This validates:
- ✅ Post content length validation
- ✅ Playwright installation
- ✅ DRY_RUN mode simulation

### Step 5: Register MCP Server with Claude Code

**Option A: Command Line**
```bash
claude mcp add browser-linkedin -- node C:/Users/mehre/Desktop/AI_Employee_Vault/mcp/browser-linkedin/index.js
```

**Option B: Manual Configuration**

Edit your Claude Code config file (usually `~/.claude/config.json` or similar):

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

### Step 6: Verify MCP Server

Restart Claude Code and check MCP server status:

```bash
claude mcp list
```

You should see `browser-linkedin` in the list.

### Step 7: Test with DRY_RUN

Create a test post approval file:

```bash
cat > Pending_Approval/LINKEDIN_POST_test.md << 'EOF'
---
type: linkedin_post
created: 2026-02-16T16:00:00Z
status: pending_approval
---

# LinkedIn Post - Test

## Post Content
This is a test post to verify the LinkedIn auto-posting system works correctly.

Testing features:
✅ Post generation
✅ Approval workflow
✅ Browser automation
✅ Manual review

What's one automation you wish you had?

#AI #Automation #Testing

## Metadata
- Best time to post: Tuesday 9 AM
- Suggested emoji: 🚀

## Approval Instructions
Move to /Approved to test posting (DRY_RUN mode)
EOF
```

Move to Approved and ask Claude to process it:
```bash
mv Pending_Approval/LINKEDIN_POST_test.md Approved/
```

Then tell Claude: "Process approved LinkedIn posts"

### Step 8: Enable Live Posting (Optional)

⚠️ **Only after testing DRY_RUN mode successfully**

Edit your MCP config to set `DRY_RUN=false`:

```json
{
  "mcpServers": {
    "browser-linkedin": {
      "command": "node",
      "args": ["C:/Users/mehre/Desktop/AI_Employee_Vault/mcp/browser-linkedin/index.js"],
      "env": {
        "DRY_RUN": "false"
      }
    }
  }
}
```

Restart Claude Code for changes to take effect.

## Usage

### Generate a LinkedIn Post

**Trigger the post-linkedin skill:**

```
"Generate a LinkedIn post about our recent email automation achievement"
```

Claude will:
1. Read Business_Goals.md and Company_Handbook.md
2. Analyze recent activity in /Done
3. Generate professional post content
4. Create approval file in /Pending_Approval

### Review and Approve

1. Open the file in `/Pending_Approval/LINKEDIN_POST_{timestamp}.md`
2. Review the post content
3. Edit if needed (maintain tone and structure)
4. Move to `/Approved` folder when ready

### Publish the Post

**Trigger the send-approved-linkedin-post skill:**

```
"Publish approved LinkedIn posts"
```

Claude will:
1. Read approved post from /Approved
2. Call browser-linkedin MCP server
3. Browser opens with post draft
4. **You manually click "Post" button**
5. File moved to /Done
6. Dashboard updated

## Safety Features

### 1. DRY_RUN Default
- Default: `DRY_RUN=true`
- No actual browser actions
- Safe for testing

### 2. Manual Approval Required
- All posts go through /Pending_Approval
- You review before moving to /Approved
- No auto-posting without your action

### 3. Manual Post Button Click
- Even with `DRY_RUN=false`, browser pauses
- You must click "Post" button manually
- Final safety check before publishing

### 4. Session Security
- LinkedIn session stored in `secure/` directory
- Add to `.gitignore` to avoid committing
- Re-authenticate if session expires

## Troubleshooting

### "not_logged_in" Error

**Problem:** LinkedIn session expired

**Solution:**
```bash
cd mcp/browser-linkedin
node login.js
```

### MCP Server Not Found

**Problem:** Server not registered with Claude Code

**Solution:**
```bash
claude mcp add browser-linkedin -- node C:/Users/mehre/Desktop/AI_Employee_Vault/mcp/browser-linkedin/index.js
claude mcp list  # Verify it appears
```

### Browser Not Opening

**Problem:** Playwright not installed

**Solution:**
```bash
cd mcp/browser-linkedin
npx playwright install chromium
```

### Post Button Not Found

**Problem:** LinkedIn UI changed

**Solution:**
- Check browser window for errors
- LinkedIn may have updated their UI
- Post manually and report issue

### Character Count Error

**Problem:** Post too short or too long

**Solution:**
- Minimum: 100 characters
- Maximum: 3000 characters
- Edit post content in approval file

## Best Practices

### Posting Frequency
- 2-3 posts per week maximum
- Avoid daily posting (looks spammy)
- Space posts 2-3 days apart

### Best Times to Post
- **Tuesday-Thursday**: Highest engagement
- **8-10 AM**: Morning commute
- **12-1 PM**: Lunch break
- **5-6 PM**: Evening commute

### Content Guidelines
- **Hook**: Grab attention in first line
- **Value**: Provide useful insights
- **CTA**: Clear call to action
- **Hashtags**: 3-5 relevant tags
- **Length**: 150-250 words optimal

### Tone (from Company_Handbook.md)
- Professional but conversational
- Value-first, not self-promotional
- Authentic and genuine
- Sales-oriented but subtle
- Polite and respectful

## File Locations

```
AI_Employee_Vault/
├── Agent_Skills/
│   ├── post-linkedin/
│   │   └── SKILL.md
│   └── send-approved-linkedin-post/
│       └── SKILL.md
├── mcp/
│   └── browser-linkedin/
│       ├── index.js
│       ├── login.js
│       ├── test.js
│       ├── package.json
│       └── README.md
├── secure/
│   └── linkedin_session/
│       └── context/
│           └── state.json (auto-generated)
├── Pending_Approval/
│   └── LINKEDIN_POST_{timestamp}.md
├── Approved/
│   └── LINKEDIN_POST_{timestamp}.md (after review)
└── Done/
    └── LINKEDIN_POST_{timestamp}.md (after posting)
```

## Security Checklist

- [ ] Add `secure/` to `.gitignore`
- [ ] Never commit `state.json` session file
- [ ] Keep `DRY_RUN=true` until fully tested
- [ ] Review all posts before approving
- [ ] Manually click "Post" button (final check)
- [ ] Verify post appears on LinkedIn after publishing

## Add to .gitignore

Add these lines to your `.gitignore`:

```
# LinkedIn session data
secure/linkedin_session/
mcp/browser-linkedin/node_modules/
```

## Next Steps

1. ✅ Complete setup steps above
2. ✅ Test with DRY_RUN mode
3. ✅ Generate your first post
4. ✅ Review and approve
5. ✅ Publish with manual verification
6. 📊 Track results in Dashboard

## Support

For issues:
1. Check troubleshooting section above
2. Review `mcp/browser-linkedin/README.md`
3. Test with `node test.js`
4. Check Claude Code MCP logs

## Future Enhancements

- [ ] Scheduled posting
- [ ] Image upload support
- [ ] LinkedIn articles
- [ ] Engagement tracking
- [ ] Comment auto-reply
- [ ] A/B testing different hooks

---

**Status:** Silver Tier Feature - Ready for Use
**Last Updated:** 2026-02-16
