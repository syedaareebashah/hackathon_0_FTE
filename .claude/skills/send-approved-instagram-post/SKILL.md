---
name: send-approved-instagram-post
description: Execute approved Instagram posts via MCP
---

# Send Approved Instagram Post Skill

## Purpose
Execute Instagram posts that have been approved by moving them from `/Pending_Approval` to `/Approved`.

## When to Use
- Automatically triggered when files appear in `/Approved` with type `instagram_post`
- Part of the approval workflow for Instagram posting

## Process Flow

### 1. Detect Approved Post
Monitor `/Approved` folder for files matching `INSTAGRAM_POST_*.md`

### 2. Read and Validate
- Read file content
- Extract caption and image_path
- Verify type is `instagram_post`
- Check if image exists (if provided)
- Check DRY_RUN environment variable

### 3. Execute Post
- Invoke `draft_instagram_post` MCP tool
- Pass caption, image_path, and dry_run flag
- Wait for response

### 4. Log Result
Create log entry in `/Logs/YYYY-MM-DD_instagram.log`:
```
[TIMESTAMP] [INFO] Instagram post executed
[TIMESTAMP] [INFO] Caption: [First 100 chars]
[TIMESTAMP] [INFO] Image: [path or "none"]
[TIMESTAMP] [INFO] Character count: XXX
[TIMESTAMP] [INFO] Result: Success/Failure
[TIMESTAMP] [INFO] DRY_RUN: true/false
```

### 5. Cleanup
- Move approval file from `/Approved` to `/Done`
- Update Dashboard with post activity
- Send completion notification

## Safety Checks
- ✅ Verify file type is `instagram_post`
- ✅ Check DRY_RUN mode (default: true)
- ✅ Validate caption is not empty
- ✅ Verify image exists if path provided
- ✅ Check image format (JPG, PNG)
- ✅ Log all actions for audit trail

## File Format Expectations
**Input:** `/Approved/INSTAGRAM_POST_{timestamp}.md`
```markdown
---
type: instagram_post
created: YYYY-MM-DD HH:MM:SS
status: approved
image_path: /path/to/image.jpg (optional)
---

# Instagram Post - [Topic]

## Caption
[Caption text with hashtags]

## Image
- Path: /path/to/image.jpg
```

**Output:** Log entry in `/Logs/YYYY-MM-DD_instagram.log`

## Success Criteria
- MCP tool invoked successfully
- Image uploaded (if provided)
- Caption added
- Result logged
- File moved to `/Done`
- Dashboard updated

## Failure Paths
- **MCP error:** Log error, move file to `/Rejected` with error note
- **Invalid file format:** Log warning, move to `/Rejected`
- **Empty caption:** Log error, move to `/Rejected`
- **Image not found:** Log warning, proceed with text-only post
- **Image wrong format:** Log error, move to `/Rejected`

## Related Skills
- `post-instagram` - Creates Instagram posts for approval
- `send-approved-facebook-post` - Similar for Facebook
- `send-approved-twitter-post` - Similar for Twitter/X

## Notes
- Always check DRY_RUN environment variable
- Default to DRY_RUN=true for safety
- Manual verification recommended even after posting
- Browser window will open for manual review before posting
- Instagram requires manual login on first use
