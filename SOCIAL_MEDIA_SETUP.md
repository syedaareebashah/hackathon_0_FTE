# Social Media Integration Setup Guide

**Facebook, Instagram, and Twitter/X Integration**

---

## Overview

This guide covers setting up automated posting to Facebook, Instagram, and Twitter/X using browser automation via MCP servers.

**Features:**
- ✅ Facebook posts with approval workflow
- ✅ Instagram posts with images and captions
- ✅ Twitter/X posts (280 character limit)
- ✅ Weekly social media summary
- ✅ Scheduled posts (Mon/Wed/Fri)
- ✅ DRY_RUN mode for testing

---

## Prerequisites

- Node.js 16+ installed
- Playwright installed
- Active accounts on Facebook, Instagram, Twitter/X
- Claude CLI with MCP support

---

## Step 1: Install Dependencies

### Install Playwright for MCP Servers

```bash
# Navigate to Facebook/Instagram MCP server
cd mcp/browser-fb-ig
npm install

# Navigate to Twitter MCP server
cd ../browser-twitter
npm install

# Install Playwright browsers (one-time setup)
npx playwright install chromium
```

---

## Step 2: Register MCP Servers

### Option A: Using Claude CLI (Recommended)

```bash
# Register Facebook/Instagram MCP server
claude mcp add browser-fb-ig -- node ./mcp/browser-fb-ig/index.js

# Register Twitter/X MCP server
claude mcp add browser-twitter -- node ./mcp/browser-twitter/index.js
```

### Option B: Manual Configuration

Edit `.claude.json` and add:

```json
{
  "mcpServers": {
    "browser-fb-ig": {
      "command": "node",
      "args": ["mcp/browser-fb-ig/index.js"],
      "env": {
        "DRY_RUN": "true"
      }
    },
    "browser-twitter": {
      "command": "node",
      "args": ["mcp/browser-twitter/index.js"],
      "env": {
        "DRY_RUN": "true"
      }
    },
    "odoo": {
      "command": "python",
      "args": ["mcp/odoo-mcp/odoo_mcp.py"],
      "env": {
        "ODOO_URL": "http://localhost:8069",
        "ODOO_DB": "ai_employee_db",
        "DRY_RUN": "true"
      }
    },
    "whatsapp-mcp": {
      "command": "node",
      "args": ["mcp/whatsapp-mcp/index.js"],
      "env": {
        "DRY_RUN": "false"
      }
    }
  }
}
```

---

## Step 3: First-Time Authentication

### Facebook & Instagram

1. **Start in DRY_RUN mode** (default)
2. **Generate a test post:**
   ```bash
   # Use Claude CLI
   claude "Use post-facebook skill to generate a test post"
   ```
3. **Approve the post:**
   - Check `/Pending_Approval/FACEBOOK_POST_*.md`
   - Move to `/Approved` folder
4. **Browser will open automatically**
5. **Log in to Facebook** when prompted
6. **Session saved** to `secure/fb_ig_session/`
7. **Repeat for Instagram** (uses same session)

### Twitter/X

1. **Start in DRY_RUN mode** (default)
2. **Generate a test tweet:**
   ```bash
   claude "Use post-twitter skill to generate a test tweet"
   ```
3. **Approve the tweet:**
   - Check `/Pending_Approval/TWITTER_POST_*.md`
   - Move to `/Approved` folder
4. **Browser will open automatically**
5. **Log in to Twitter/X** when prompted
6. **Session saved** to `secure/twitter_session/`

---

## Step 4: Test in DRY_RUN Mode

### Test Facebook Post

```bash
# Generate post
claude "Use post-facebook skill to create a post about our AI automation milestone"

# Check pending approval
cat Pending_Approval/FACEBOOK_POST_*.md

# Approve (move to Approved folder)
mv Pending_Approval/FACEBOOK_POST_*.md Approved/

# Execute (will simulate in DRY_RUN mode)
claude "Use send-approved-facebook-post skill"

# Check logs
tail -f Logs/$(date +%Y-%m-%d)_facebook.log
```

### Test Instagram Post

```bash
# Generate post with caption
claude "Use post-instagram skill to create a post about our team achievement"

# Check pending approval
cat Pending_Approval/INSTAGRAM_POST_*.md

# Approve
mv Pending_Approval/INSTAGRAM_POST_*.md Approved/

# Execute (will simulate in DRY_RUN mode)
claude "Use send-approved-instagram-post skill"

# Check logs
tail -f Logs/$(date +%Y-%m-%d)_instagram.log
```

### Test Twitter/X Post

```bash
# Generate tweet
claude "Use post-twitter skill to create a tweet about our productivity gains"

# Check pending approval
cat Pending_Approval/TWITTER_POST_*.md

# Approve
mv Pending_Approval/TWITTER_POST_*.md Approved/

# Execute (will simulate in DRY_RUN mode)
claude "Use send-approved-twitter-post skill"

# Check logs
tail -f Logs/$(date +%Y-%m-%d)_twitter.log
```

---

## Step 5: Enable Live Posting

**⚠️ Only after successful DRY_RUN tests!**

Edit `.claude.json` and change:

```json
{
  "mcpServers": {
    "browser-fb-ig": {
      "env": {
        "DRY_RUN": "false"  // Changed from "true"
      }
    },
    "browser-twitter": {
      "env": {
        "DRY_RUN": "false"  // Changed from "true"
      }
    }
  }
}
```

**Restart Claude CLI** for changes to take effect.

---

## Scheduled Posts

The orchestrator automatically schedules social media posts:

### Schedule
- **Monday 10 AM PKT:** Facebook, Instagram, Twitter/X
- **Wednesday 2 PM PKT:** Facebook, Twitter/X
- **Friday 4 PM PKT:** Instagram, Twitter/X
- **Sunday 8 PM PKT:** Social media summary

### How It Works
1. Orchestrator triggers skill at scheduled time
2. Skill generates post based on Business_Goals.md and recent activity
3. Post saved to `/Pending_Approval`
4. **Human reviews and approves** (move to `/Approved`)
5. Orchestrator detects approved post
6. Executes via MCP server
7. Logs result and updates Dashboard

---

## Approval Workflow

### All posts require human approval:

1. **Generated:** Skill creates post in `/Pending_Approval`
2. **Review:** Human reads content, checks for errors
3. **Approve:** Move file to `/Approved` folder
4. **Execute:** Orchestrator auto-triggers execution skill
5. **Post:** Browser opens, post drafted, manual click to publish
6. **Archive:** File moved to `/Done`, Dashboard updated

### Safety Features
- ✅ DRY_RUN mode by default
- ✅ Human approval required
- ✅ Manual publish button click
- ✅ Complete audit trail in logs
- ✅ Session persistence (no repeated logins)

---

## Character Limits

| Platform | Limit | Optimal |
|----------|-------|---------|
| Facebook | None | 100-300 words |
| Instagram | 2,200 chars | 150-200 chars + hashtags |
| Twitter/X | 280 chars | 240-270 chars |

---

## Best Practices

### Content Strategy
- **Facebook:** Longer-form, storytelling, engagement questions
- **Instagram:** Visual-first, 10-30 hashtags, line breaks
- **Twitter/X:** Concise, punchy, 1-3 hashtags, threads for longer content

### Posting Times (PKT)
- **Morning:** 9 AM - 11 AM (high engagement)
- **Lunch:** 12 PM - 2 PM (peak browsing)
- **Evening:** 7 PM - 9 PM (after work)

### Hashtag Strategy
- **Facebook:** 2-5 hashtags
- **Instagram:** 10-30 hashtags (use all 30 for max reach)
- **Twitter/X:** 1-3 hashtags (more looks spammy)

---

## Weekly Social Summary

Every Sunday at 8 PM PKT, the system generates a comprehensive social media summary:

**Includes:**
- Posts published per platform
- Character counts and hashtag usage
- Content themes and topics
- Estimated reach and engagement
- Recommendations for next week

**Location:** `/Briefings/YYYY-MM-DD_Social_Media_Summary.md`

---

## Troubleshooting

### "Session expired" Error

```bash
# Delete old session
rm -rf secure/fb_ig_session/
rm -rf secure/twitter_session/

# Re-authenticate
# Generate and approve a test post
# Browser will open for login
```

### "Character limit exceeded" Error

**Twitter/X:**
- Trim tweet to 280 characters
- Or split into thread (multiple tweets)

**Instagram:**
- Trim caption to 2,200 characters
- Move hashtags to first comment if needed

### "Image not found" Error (Instagram)

```bash
# Verify image exists
ls -lh /path/to/image.jpg

# Check image format (JPG, PNG only)
file /path/to/image.jpg

# Check image size (< 30 MB)
du -h /path/to/image.jpg
```

### Posts Not Scheduling

```bash
# Check orchestrator is running
ps aux | grep orchestrator.py

# Check orchestrator logs
tail -f Logs/$(date +%Y-%m-%d)_orchestrator.log

# Verify schedule in orchestrator.py
grep "schedule.every" orchestrator.py
```

---

## Manual Posting

### Generate Post On-Demand

```bash
# Facebook
claude "Use post-facebook skill to create a post about [topic]"

# Instagram
claude "Use post-instagram skill to create a post about [topic]"

# Twitter/X
claude "Use post-twitter skill to create a tweet about [topic]"
```

### Generate Social Summary On-Demand

```bash
claude "Use generate-social-summary skill"

# Check output
cat Briefings/$(date +%Y-%m-%d)_Social_Media_Summary.md
```

---

## Security & Privacy

### Session Storage
- Sessions stored in `secure/fb_ig_session/` and `secure/twitter_session/`
- Add to `.gitignore` to prevent committing credentials
- Sessions persist across restarts (no repeated logins)

### DRY_RUN Mode
- Always test in DRY_RUN mode first
- Simulates posting without actually publishing
- Logs all actions for review

### Audit Trail
- All posts logged to `/Logs/YYYY-MM-DD_[platform].log`
- Approved posts archived in `/Done`
- Dashboard tracks all activity

---

## Related Documentation

- **Skills:** See `.claude/skills/post-facebook/SKILL.md` (and similar)
- **MCP Servers:** See `mcp/browser-fb-ig/index.js` and `mcp/browser-twitter/index.js`
- **Orchestrator:** See `orchestrator.py` for scheduling logic
- **Dashboard:** See `Dashboard.md` for real-time status

---

## Quick Reference

```bash
# Check MCP servers
claude mcp list

# Generate test posts
claude "Use post-facebook skill"
claude "Use post-instagram skill"
claude "Use post-twitter skill"

# Check pending approvals
ls -lh Pending_Approval/

# Approve post
mv Pending_Approval/FACEBOOK_POST_*.md Approved/

# Check logs
tail -f Logs/$(date +%Y-%m-%d)_facebook.log
tail -f Logs/$(date +%Y-%m-%d)_instagram.log
tail -f Logs/$(date +%Y-%m-%d)_twitter.log

# Generate social summary
claude "Use generate-social-summary skill"
```

---

**🎉 Social media integration complete! Your AI Employee can now post to Facebook, Instagram, and Twitter/X with full approval workflow.**
