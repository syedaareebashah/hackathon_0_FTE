---
name: send-approved-facebook-post
description: Execute approved Facebook posts via MCP
---

# Send Approved Facebook Post Skill

## Purpose
Execute Facebook posts that have been approved by moving them from `/Pending_Approval` to `/Approved`.

## When to Use
- Automatically triggered when files appear in `/Approved` with type `facebook_post`
- Part of the approval workflow for Facebook posting

## Process Flow

### 1. Detect Approved Post
Monitor `/Approved` folder for files matching `FACEBOOK_POST_*.md`

### 2. Read and Validate
- Read file content
- Extract post text
- Verify type is `facebook_post`
- Check DRY_RUN environment variable

### 3. Execute Post
- Invoke `draft_facebook_post` MCP tool
- Pass text and dry_run flag
- Wait for response

### 4. Log Result
Create log entry in `/Logs/YYYY-MM-DD_facebook.log`:
```
[TIMESTAMP] [INFO] Facebook post executed
[TIMESTAMP] [INFO] Text: [First 100 chars]
[TIMESTAMP] [INFO] Character count: XXX
[TIMESTAMP] [INFO] Result: Success/Failure
[TIMESTAMP] [INFO] DRY_RUN: true/false
```

### 5. Cleanup
- Move approval file from `/Approved` to `/Done`
- Update Dashboard with post activity
- Send completion notification

## Safety Checks
- ✅ Verify file type is `facebook_post`
- ✅ Check DRY_RUN mode (default: true)
- ✅ Validate post content is not empty
- ✅ Log all actions for audit trail

## File Format Expectations
**Input:** `/Approved/FACEBOOK_POST_{timestamp}.md`
```markdown
---
type: facebook_post
created: YYYY-MM-DD HH:MM:SS
status: approved
---

# Facebook Post - [Topic]

## Post Content
[Post text]
```

**Output:** Log entry in `/Logs/YYYY-MM-DD_facebook.log`

## Success Criteria
- MCP tool invoked successfully
- Result logged
- File moved to `/Done`
- Dashboard updated

## Failure Paths
- **MCP error:** Log error, move file to `/Rejected` with error note
- **Invalid file format:** Log warning, move to `/Rejected`
- **Empty content:** Log error, move to `/Rejected`

## Related Skills
- `post-facebook` - Creates Facebook posts for approval
- `send-approved-instagram-post` - Similar for Instagram
- `send-approved-twitter-post` - Similar for Twitter/X

## Notes
- Always check DRY_RUN environment variable
- Default to DRY_RUN=true for safety
- Manual verification recommended even after posting
- Browser window will open for manual review before posting
