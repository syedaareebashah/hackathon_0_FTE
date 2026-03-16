# Social Media Integration - Quick Reference

**Facebook, Instagram, Twitter/X - At a Glance**

---

## Quick Commands

### Generate Posts
```bash
# Facebook
claude "Use post-facebook skill to create a post about [topic]"

# Instagram
claude "Use post-instagram skill to create a post about [topic]"

# Twitter/X
claude "Use post-twitter skill to create a tweet about [topic]"
```

### Approve Posts
```bash
# View pending
ls -lh Pending_Approval/

# Approve
mv Pending_Approval/FACEBOOK_POST_*.md Approved/
mv Pending_Approval/INSTAGRAM_POST_*.md Approved/
mv Pending_Approval/TWITTER_POST_*.md Approved/
```

### Execute Posts
```bash
# Execution happens automatically when orchestrator detects approved files
# Or trigger manually:
claude "Use send-approved-facebook-post skill"
claude "Use send-approved-instagram-post skill"
claude "Use send-approved-twitter-post skill"
```

### Generate Summary
```bash
claude "Use generate-social-summary skill"
cat Briefings/$(date +%Y-%m-%d)_Social_Media_Summary.md
```

---

## Platform Limits

| Platform | Character Limit | Hashtags | Image |
|----------|----------------|----------|-------|
| Facebook | None (100-300 words optimal) | 2-5 | Optional |
| Instagram | 2,200 chars | 10-30 | Optional |
| Twitter/X | 280 chars | 1-3 | No |

---

## Posting Schedule

| Day | Time (PKT) | Platforms |
|-----|------------|-----------|
| Monday | 10 AM | Facebook, Instagram, Twitter/X |
| Wednesday | 2 PM | Facebook, Twitter/X |
| Friday | 4 PM | Instagram, Twitter/X |
| Sunday | 8 PM | Social Summary |

**Total:** 8 posts/week (3 FB, 3 IG, 5 X) + 1 summary

---

## File Locations

```
/Pending_Approval/     ← Posts awaiting approval
/Approved/             ← Approved posts ready to execute
/Done/                 ← Completed posts (archive)
/Briefings/            ← Weekly social summaries
/Logs/                 ← Daily logs (facebook.log, instagram.log, twitter.log)
secure/fb_ig_session/  ← Facebook/Instagram session
secure/twitter_session/ ← Twitter/X session
```

---

## MCP Servers

```bash
# Check status
claude mcp list

# Register (if needed)
claude mcp add browser-fb-ig -- node ./mcp/browser-fb-ig/index.js
claude mcp add browser-twitter -- node ./mcp/browser-twitter/index.js
```

---

## DRY_RUN Mode

**Default:** DRY_RUN=true (simulates posting)

**Enable Live Posting:**
Edit `.claude.json`:
```json
{
  "mcpServers": {
    "browser-fb-ig": {
      "env": { "DRY_RUN": "false" }
    },
    "browser-twitter": {
      "env": { "DRY_RUN": "false" }
    }
  }
}
```

---

## Troubleshooting

### "Session expired"
```bash
rm -rf secure/fb_ig_session/
rm -rf secure/twitter_session/
# Re-authenticate on next post
```

### "Character limit exceeded"
- Twitter/X: Trim to 280 chars or split into thread
- Instagram: Trim to 2,200 chars

### "MCP server not found"
```bash
claude mcp list
claude mcp add browser-fb-ig -- node ./mcp/browser-fb-ig/index.js
```

---

## Documentation

- **Setup:** SOCIAL_MEDIA_SETUP.md (12KB)
- **Testing:** SOCIAL_MEDIA_TEST.md (8KB)
- **Complete:** SOCIAL_MEDIA_COMPLETE.md (5KB)
- **Quick Ref:** SOCIAL_MEDIA_QUICKREF.md (this file)

---

**🎉 Social media integration ready! Generate, approve, and post to Facebook, Instagram, and Twitter/X with full automation.**
