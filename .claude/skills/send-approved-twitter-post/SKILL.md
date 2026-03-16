---
name: send-approved-twitter-post
description: Execute approved Twitter/X posts via MCP
---

# Send Approved Twitter/X Post Skill

## Purpose
Execute Twitter/X posts that have been approved by moving them from `/Pending_Approval` to `/Approved`.

## When to Use
- Automatically triggered when files appear in `/Approved` with type `twitter_post`
- Part of the approval workflow for Twitter/X posting

## Process Flow

### 1. Detect Approved Post
Monitor `/Approved` folder for files matching `TWITTER_POST_*.md`

### 2. Read and Validate
- Read file content
- Extract tweet text
- Verify type is `twitter_post`
- Check character count (must be ≤ 280)
- Check DRY_RUN environment variable

### 3. Execute Post
- Invoke `draft_twitter_post` MCP tool
- Pass text and dry_run flag
- Wait for response

### 4. Log Result
Create log entry in `/Logs/YYYY-MM-DD_twitter.log`:
```
[TIMESTAMP] [INFO] Twitter/X post executed
[TIMESTAMP] [INFO] Text: [Full tweet]
[TIMESTAMP] [INFO] Character count: XXX / 280
[TIMESTAMP] [INFO] Result: Success/Failure
[TIMESTAMP] [INFO] DRY_RUN: true/false
```

### 5. Cleanup
- Move approval file from `/Approved` to `/Done`
- Update Dashboard with post activity
- Send completion notification

## Safety Checks
- ✅ Verify file type is `twitter_post`
- ✅ Check DRY_RUN mode (default: true)
- ✅ Validate tweet is not empty
- ✅ Verify character count ≤ 280
- ✅ Log all actions for audit trail

## File Format Expectations
**Input:** `/Approved/TWITTER_POST_{timestamp}.md`
```markdown
---
type: twitter_post
created: YYYY-MM-DD HH:MM:SS
status: approved
---

# Twitter/X Post - [Topic]

## Tweet Content
[Tweet text - max 280 chars]

## Metadata
- Character count: XXX / 280
```

**Output:** Log entry in `/Logs/YYYY-MM-DD_twitter.log`

## Success Criteria
- MCP tool invoked successfully
- Tweet under 280 characters
- Result logged
- File moved to `/Done`
- Dashboard updated

## Failure Paths
- **MCP error:** Log error, move file to `/Rejected` with error note
- **Invalid file format:** Log warning, move to `/Rejected`
- **Empty content:** Log error, move to `/Rejected`
- **Over 280 chars:** Log error, move to `/Rejected` with note to trim

## Thread Support
If the approved file contains multiple tweets (thread):
- Post first tweet
- Wait for confirmation
- Post subsequent tweets as replies
- Log each tweet separately

## Related Skills
- `post-twitter` - Creates Twitter/X posts for approval
- `send-approved-facebook-post` - Similar for Facebook
- `send-approved-instagram-post` - Similar for Instagram

## Notes
- Always check DRY_RUN environment variable
- Default to DRY_RUN=true for safety
- Manual verification recommended even after posting
- Browser window will open for manual review before posting
- Twitter/X requires manual login on first use
- Character limit is strict (280 including spaces, hashtags, emoji)
