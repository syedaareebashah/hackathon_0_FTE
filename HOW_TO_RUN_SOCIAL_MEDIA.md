# How to Run Social Media Integration

**Quick Start Guide - Get posting in 10 minutes**

---

## Prerequisites Check

```bash
# Check if you have the required tools
node --version    # Should be 16+
npm --version     # Should be 8+
python --version  # Should be 3.8+
```

If missing, install:
- **Node.js:** https://nodejs.org/
- **Python:** https://www.python.org/

---

## Step 1: Install Dependencies (2 minutes)

```bash
cd C:\Users\mehre\Desktop\AI_Employee_Vault

# Install Facebook/Instagram MCP dependencies
cd mcp/browser-fb-ig
npm install

# Install Twitter/X MCP dependencies
cd ../browser-twitter
npm install

# Install Playwright browsers (one-time, ~200MB download)
npx playwright install chromium

# Go back to root
cd ../..
```

---

## Step 2: Register MCP Servers (1 minute)

```bash
# Register Facebook/Instagram MCP
claude mcp add browser-fb-ig -- node ./mcp/browser-fb-ig/index.js

# Register Twitter/X MCP
claude mcp add browser-twitter -- node ./mcp/browser-twitter/index.js

# Verify registration
claude mcp list
```

You should see:
```
browser-fb-ig
browser-twitter
whatsapp-mcp
odoo
```

---

## Step 3: Generate Your First Post (2 minutes)

### Option A: Using Claude CLI (Recommended)

```bash
# Generate a Facebook post
claude "Use post-facebook skill to create a post about our latest achievement"

# Generate an Instagram post
claude "Use post-instagram skill to create a post about our team"

# Generate a Twitter/X post
claude "Use post-twitter skill to create a tweet about productivity"
```

### Option B: Manual Creation

Create a file in `Pending_Approval/` following the format in the test posts.

---

## Step 4: Review and Approve (1 minute)

```bash
# View pending posts
ls Pending_Approval/

# Read a post
cat Pending_Approval/FACEBOOK_POST_*.md

# Approve by moving to Approved folder
mv Pending_Approval/FACEBOOK_POST_*.md Approved/
```

---

## Step 5: Execute Post (DRY_RUN Mode) (1 minute)

The orchestrator will auto-detect approved posts, OR trigger manually:

```bash
# Execute Facebook post
claude "Use send-approved-facebook-post skill"

# Execute Instagram post
claude "Use send-approved-instagram-post skill"

# Execute Twitter/X post
claude "Use send-approved-twitter-post skill"
```

**In DRY_RUN mode (default):**
- Posts are simulated (not actually posted)
- Logs created in `Logs/` folder
- Files moved to `Done/`
- Dashboard updated

---

## Step 6: Check Results (1 minute)

```bash
# View logs
tail -f Logs/2026-02-26_facebook.log
tail -f Logs/2026-02-26_instagram.log
tail -f Logs/2026-02-26_twitter.log

# View Dashboard
cat Dashboard.md

# View completed posts
ls Done/*POST*.md
```

---

## Using Automated Scheduling

### Start the Orchestrator

```bash
# Windows
start_orchestrator.bat

# Linux/Mac
./start_orchestrator.sh
```

**What it does:**
- Runs all watchers (Gmail, WhatsApp, filesystem)
- Schedules social media posts:
  - **Monday 10 AM PKT:** Facebook, Instagram, Twitter/X
  - **Wednesday 2 PM PKT:** Facebook, Twitter/X
  - **Friday 4 PM PKT:** Instagram, Twitter/X
  - **Sunday 8 PM PKT:** Social media summary

**Posts still require approval:**
- Orchestrator generates posts → `Pending_Approval/`
- You review and move to `Approved/`
- Orchestrator executes automatically

---

## Enable Live Posting (Optional)

**⚠️ Only after testing in DRY_RUN mode!**

### Edit `.claude.json`:

```json
{
  "mcpServers": {
    "browser-fb-ig": {
      "command": "node",
      "args": ["mcp/browser-fb-ig/index.js"],
      "env": {
        "DRY_RUN": "false"  // Changed from "true"
      }
    },
    "browser-twitter": {
      "command": "node",
      "args": ["mcp/browser-twitter/index.js"],
      "env": {
        "DRY_RUN": "false"  // Changed from "true"
      }
    }
  }
}
```

### Restart Claude CLI

```bash
# Close and reopen your terminal
# Or restart Claude CLI
```

### First-Time Authentication

When you execute a post with `DRY_RUN: "false"`:

1. **Browser opens automatically**
2. **Log in to Facebook/Instagram or Twitter/X**
3. **Session saved** to `secure/fb_ig_session/` or `secure/twitter_session/`
4. **Post drafted** in composer
5. **Manually click Post/Share button**
6. **Done!** Future posts use saved session

---

## Common Workflows

### Daily Manual Posting

```bash
# 1. Generate post
claude "Use post-facebook skill to create a post about [topic]"

# 2. Review
cat Pending_Approval/FACEBOOK_POST_*.md

# 3. Approve
mv Pending_Approval/FACEBOOK_POST_*.md Approved/

# 4. Execute
claude "Use send-approved-facebook-post skill"

# 5. Check logs
tail Logs/$(date +%Y-%m-%d)_facebook.log
```

### Weekly Summary

```bash
# Generate summary (or wait for Sunday 8 PM PKT)
claude "Use generate-social-summary skill"

# View summary
cat Briefings/$(date +%Y-%m-%d)_Social_Media_Summary.md
```

### Automated Posting (with Orchestrator)

```bash
# 1. Start orchestrator
start_orchestrator.bat

# 2. Wait for scheduled time (Mon/Wed/Fri)
# 3. Check Pending_Approval for generated posts
ls Pending_Approval/

# 4. Review and approve
mv Pending_Approval/FACEBOOK_POST_*.md Approved/

# 5. Orchestrator auto-executes
# 6. Check Dashboard for updates
cat Dashboard.md
```

---

## Monitoring

### Check System Status

```bash
# View Dashboard
cat Dashboard.md

# Check pending approvals
ls Pending_Approval/

# View recent logs
tail -f Logs/$(date +%Y-%m-%d)_orchestrator.log

# Check MCP servers
claude mcp list
```

### View Post History

```bash
# All completed posts
ls Done/*POST*.md

# Facebook posts
ls Done/FACEBOOK_POST_*.md

# Instagram posts
ls Done/INSTAGRAM_POST_*.md

# Twitter/X posts
ls Done/TWITTER_POST_*.md
```

---

## Troubleshooting

### "MCP server not found"

```bash
# Re-register servers
claude mcp add browser-fb-ig -- node ./mcp/browser-fb-ig/index.js
claude mcp add browser-twitter -- node ./mcp/browser-twitter/index.js

# Verify
claude mcp list
```

### "npm install failed"

```bash
# Update npm
npm install -g npm@latest

# Try again
cd mcp/browser-fb-ig
npm install
```

### "Playwright install failed"

```bash
# Install manually
cd mcp/browser-fb-ig
npx playwright install chromium --with-deps
```

### "Session expired"

```bash
# Delete old session
rm -rf secure/fb_ig_session/
rm -rf secure/twitter_session/

# Re-authenticate on next post
```

---

## Quick Reference

| Task | Command |
|------|---------|
| Generate Facebook post | `claude "Use post-facebook skill"` |
| Generate Instagram post | `claude "Use post-instagram skill"` |
| Generate Twitter post | `claude "Use post-twitter skill"` |
| Approve post | `mv Pending_Approval/POST_*.md Approved/` |
| Execute post | `claude "Use send-approved-[platform]-post skill"` |
| Generate summary | `claude "Use generate-social-summary skill"` |
| Start orchestrator | `start_orchestrator.bat` |
| Check status | `cat Dashboard.md` |
| View logs | `tail -f Logs/$(date +%Y-%m-%d)_[platform].log` |

---

## What Happens in DRY_RUN Mode

✅ Posts are generated
✅ Approval workflow works
✅ Logs are created
✅ Dashboard is updated
❌ Posts are NOT actually published
❌ Browser does NOT open

**Perfect for testing!**

---

## What Happens in Live Mode (DRY_RUN=false)

✅ Posts are generated
✅ Approval workflow works
✅ Browser opens automatically
✅ You log in (first time only)
✅ Post is drafted in composer
✅ You manually click Post/Share button
✅ Post is published live
✅ Logs are created
✅ Dashboard is updated

---

## Recommended Workflow

1. **Week 1:** Test in DRY_RUN mode
2. **Week 2:** Enable live posting for one platform (Twitter/X is easiest)
3. **Week 3:** Enable all platforms
4. **Week 4:** Use automated scheduling with orchestrator

---

**Need help?** See:
- `SOCIAL_MEDIA_SETUP.md` - Detailed setup
- `SOCIAL_MEDIA_TEST.md` - Test instructions
- `SOCIAL_MEDIA_QUICKREF.md` - Quick reference
