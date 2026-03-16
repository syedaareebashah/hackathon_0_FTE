# Social Media Integration - Test Instructions

**Testing Facebook, Instagram, and Twitter/X Integration**

---

## Prerequisites

Before testing, ensure:
- ✅ Node.js 16+ installed
- ✅ MCP servers registered in `.claude.json`
- ✅ Playwright installed (`npm install` in mcp directories)
- ✅ Orchestrator updated with social media schedulers
- ✅ Skills created in `.claude/skills/`

---

## Test 1: Facebook Post (DRY_RUN)

### Step 1: Generate Facebook Post

```bash
# Use Claude CLI to generate a test post
claude "Use post-facebook skill to create a post about our AI automation achieving 100 tasks milestone"
```

**Expected Output:**
- File created in `/Pending_Approval/FACEBOOK_POST_[timestamp].md`
- Contains post content with hashtags
- Character count displayed
- Risk assessment included

### Step 2: Review and Approve

```bash
# View the generated post
cat Pending_Approval/FACEBOOK_POST_*.md

# Approve by moving to Approved folder
mv Pending_Approval/FACEBOOK_POST_*.md Approved/
```

### Step 3: Execute (DRY_RUN)

```bash
# Trigger execution skill
claude "Use send-approved-facebook-post skill"
```

**Expected Output:**
- Log entry in `/Logs/YYYY-MM-DD_facebook.log`
- Message: "DRY_RUN: Facebook post simulated"
- File moved from `/Approved` to `/Done`
- Dashboard updated with activity

### Step 4: Verify

```bash
# Check logs
tail -f Logs/$(date +%Y-%m-%d)_facebook.log

# Check Dashboard
cat Dashboard.md | grep -A 5 "Recent Activity"

# Verify file moved to Done
ls -lh Done/FACEBOOK_POST_*.md
```

**✅ Test Passes If:**
- Post generated successfully
- DRY_RUN simulation logged
- File moved to Done
- Dashboard updated

---

## Test 2: Instagram Post (DRY_RUN)

### Step 1: Generate Instagram Post

```bash
# Generate post with caption
claude "Use post-instagram skill to create a post about our team's productivity gains with AI automation"
```

**Expected Output:**
- File created in `/Pending_Approval/INSTAGRAM_POST_[timestamp].md`
- Contains caption with line breaks and emoji
- 10-30 hashtags included
- Character count displayed (max 2,200)

### Step 2: Review and Approve

```bash
# View the generated post
cat Pending_Approval/INSTAGRAM_POST_*.md

# Approve
mv Pending_Approval/INSTAGRAM_POST_*.md Approved/
```

### Step 3: Execute (DRY_RUN)

```bash
# Trigger execution skill
claude "Use send-approved-instagram-post skill"
```

**Expected Output:**
- Log entry in `/Logs/YYYY-MM-DD_instagram.log`
- Message: "DRY_RUN: Instagram post simulated"
- File moved to `/Done`
- Dashboard updated

### Step 4: Verify

```bash
# Check logs
tail -f Logs/$(date +%Y-%m-%d)_instagram.log

# Check Dashboard
cat Dashboard.md | grep "Instagram"

# Verify file moved
ls -lh Done/INSTAGRAM_POST_*.md
```

**✅ Test Passes If:**
- Caption generated with proper formatting
- Hashtags included (10-30)
- DRY_RUN simulation logged
- File moved to Done

---

## Test 3: Twitter/X Post (DRY_RUN)

### Step 1: Generate Tweet

```bash
# Generate tweet (280 char limit)
claude "Use post-twitter skill to create a tweet about saving 5+ hours per week with AI automation"
```

**Expected Output:**
- File created in `/Pending_Approval/TWITTER_POST_[timestamp].md`
- Tweet text under 280 characters
- Character count displayed (XXX / 280)
- 1-3 hashtags included

### Step 2: Review and Approve

```bash
# View the generated tweet
cat Pending_Approval/TWITTER_POST_*.md

# Verify character count
wc -c Pending_Approval/TWITTER_POST_*.md

# Approve
mv Pending_Approval/TWITTER_POST_*.md Approved/
```

### Step 3: Execute (DRY_RUN)

```bash
# Trigger execution skill
claude "Use send-approved-twitter-post skill"
```

**Expected Output:**
- Log entry in `/Logs/YYYY-MM-DD_twitter.log`
- Message: "DRY_RUN: Twitter post simulated"
- Character count verified (≤ 280)
- File moved to `/Done`

### Step 4: Verify

```bash
# Check logs
tail -f Logs/$(date +%Y-%m-%d)_twitter.log

# Check Dashboard
cat Dashboard.md | grep "Twitter"

# Verify file moved
ls -lh Done/TWITTER_POST_*.md
```

**✅ Test Passes If:**
- Tweet under 280 characters
- DRY_RUN simulation logged
- File moved to Done
- Dashboard updated

---

## Test 4: Social Media Summary

### Step 1: Create Sample Posts

First, create some sample posts in `/Done` folder to simulate a week of activity:

```bash
# Create sample Facebook post
cat > Done/FACEBOOK_POST_20260224_100000.md << 'EOF'
---
type: facebook_post
created: 2026-02-24 10:00:00
status: completed
---

# Facebook Post - AI Milestone

## Post Content
🚀 Exciting news! Our AI Employee system just completed its 100th task autonomously.

From email triage to WhatsApp responses, we're saving 5+ hours every week. The future of work is here!

#AIAutomation #ProductivityTools #TechInnovation
EOF

# Create sample Instagram post
cat > Done/INSTAGRAM_POST_20260225_140000.md << 'EOF'
---
type: instagram_post
created: 2026-02-25 14:00:00
status: completed
---

# Instagram Post - Team Achievement

## Caption
✨ Behind the scenes at our AI lab ✨

Our team just hit a major milestone - 100 automated tasks completed! From triaging emails to drafting responses, our AI Employee is transforming how we work.

The best part? It learns and improves with every interaction.

#AIAutomation #TechStartup #Innovation #FutureOfWork #ProductivityHacks
EOF

# Create sample Twitter post
cat > Done/TWITTER_POST_20260226_090000.md << 'EOF'
---
type: twitter_post
created: 2026-02-26 09:00:00
status: completed
---

# Twitter/X Post - Quick Win

## Tweet Content
🚀 Just hit 100 automated tasks! Our AI Employee is saving us 5+ hours/week on email triage and WhatsApp responses.

The future of work isn't replacing humans—it's augmenting them.

#AIAutomation #ProductivityTools
EOF
```

### Step 2: Generate Summary

```bash
# Generate weekly social media summary
claude "Use generate-social-summary skill"
```

**Expected Output:**
- File created in `/Briefings/YYYY-MM-DD_Social_Media_Summary.md`
- Contains platform breakdown (Facebook, Instagram, Twitter/X)
- Metrics: post count, character count, hashtags
- Top posts identified
- Recommendations provided

### Step 3: Review Summary

```bash
# View the generated summary
cat Briefings/$(date +%Y-%m-%d)_Social_Media_Summary.md
```

**Expected Sections:**
- Executive Summary
- Platform Breakdown (FB, IG, X)
- Cross-Platform Analysis
- Content Themes
- Hashtag Performance
- Recommendations

### Step 4: Verify

```bash
# Check Dashboard update
cat Dashboard.md | grep "Social Summary"

# Verify file exists
ls -lh Briefings/*Social_Media_Summary.md
```

**✅ Test Passes If:**
- Summary generated with all sections
- All 3 sample posts included
- Metrics calculated correctly
- Recommendations provided
- Dashboard updated

---

## Test 5: Orchestrator Scheduling

### Step 1: Check Scheduler Configuration

```bash
# View orchestrator schedule
grep -A 20 "Schedule social media" orchestrator.py
```

**Expected Schedule:**
- Monday 10 AM PKT: Facebook, Instagram, Twitter/X
- Wednesday 2 PM PKT: Facebook, Twitter/X
- Friday 4 PM PKT: Instagram, Twitter/X
- Sunday 8 PM PKT: Social media summary

### Step 2: Test Manual Trigger

```bash
# Start orchestrator in background
python orchestrator.py &

# Wait a few seconds
sleep 5

# Check orchestrator logs
tail -f Logs/$(date +%Y-%m-%d)_orchestrator.log
```

**Expected Output:**
- "Social media posts scheduled: Mon/Wed/Fri"
- "Social media summary scheduled for Sunday 8 PM PKT"
- No errors in logs

### Step 3: Stop Orchestrator

```bash
# Stop orchestrator
pkill -f orchestrator.py

# Or use stop script
./stop_orchestrator.sh
```

**✅ Test Passes If:**
- Orchestrator starts without errors
- Schedulers registered successfully
- Logs show scheduled tasks
- Orchestrator stops cleanly

---

## Test 6: Live Posting (Optional)

**⚠️ Only after all DRY_RUN tests pass!**

### Step 1: Enable Live Mode

Edit `.claude.json`:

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

### Step 2: First-Time Authentication

**Facebook/Instagram:**
```bash
# Generate test post
claude "Use post-facebook skill to create a test post"

# Approve
mv Pending_Approval/FACEBOOK_POST_*.md Approved/

# Execute (browser will open)
claude "Use send-approved-facebook-post skill"

# Browser opens → Log in to Facebook
# Session saved to secure/fb_ig_session/
```

**Twitter/X:**
```bash
# Generate test tweet
claude "Use post-twitter skill to create a test tweet"

# Approve
mv Pending_Approval/TWITTER_POST_*.md Approved/

# Execute (browser will open)
claude "Use send-approved-twitter-post skill"

# Browser opens → Log in to Twitter/X
# Session saved to secure/twitter_session/
```

### Step 3: Verify Live Post

- Browser opens with post composer
- Post text filled in automatically
- **Manually click Post/Share button**
- Verify post appears on platform
- Check logs for success message

**✅ Test Passes If:**
- Browser opens successfully
- Login persists (session saved)
- Post text filled correctly
- Manual publish works
- Post visible on platform

---

## Test Results Summary

| Test | Status | Notes |
|------|--------|-------|
| Facebook DRY_RUN | ⏳ | Pending |
| Instagram DRY_RUN | ⏳ | Pending |
| Twitter/X DRY_RUN | ⏳ | Pending |
| Social Summary | ⏳ | Pending |
| Orchestrator Scheduling | ⏳ | Pending |
| Live Posting (Optional) | ⏳ | Pending |

**Update this table as you complete tests:**
- ✅ = Passed
- ❌ = Failed
- ⏳ = Pending

---

## Troubleshooting

### Test Fails: "MCP server not found"

```bash
# Check MCP registration
claude mcp list

# Re-register if needed
claude mcp add browser-fb-ig -- node ./mcp/browser-fb-ig/index.js
claude mcp add browser-twitter -- node ./mcp/browser-twitter/index.js
```

### Test Fails: "Skill not found"

```bash
# Verify skills exist
ls -lh .claude/skills/post-facebook/SKILL.md
ls -lh .claude/skills/post-instagram/SKILL.md
ls -lh .claude/skills/post-twitter/SKILL.md
```

### Test Fails: "Character limit exceeded"

**Twitter/X:**
- Edit tweet to be under 280 characters
- Or split into thread

**Instagram:**
- Trim caption to under 2,200 characters

### Test Fails: "Browser won't open"

```bash
# Install Playwright browsers
cd mcp/browser-fb-ig
npx playwright install chromium

cd ../browser-twitter
npx playwright install chromium
```

---

## Next Steps After Testing

1. ✅ All DRY_RUN tests pass
2. ✅ Social summary generates correctly
3. ✅ Orchestrator schedules tasks
4. ⏳ Enable live posting (optional)
5. ⏳ Monitor scheduled posts
6. ⏳ Review weekly social summaries

---

**🎉 Testing complete! Your AI Employee can now manage Facebook, Instagram, and Twitter/X with full approval workflow.**

**See SOCIAL_MEDIA_SETUP.md for detailed setup instructions.**
