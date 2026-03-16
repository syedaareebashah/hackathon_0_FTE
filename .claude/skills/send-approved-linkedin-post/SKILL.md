---
name: send-approved-linkedin-post
description: Use when files appear in /Approved with type linkedin_post. Read post text, invoke browser-mcp draft_linkedin_post (or post if safe). Log result, move approval file to /Done, update Dashboard. Check DRY_RUN first. If real post, add disclaimer to Dashboard about manual verification recommended.
triggers:
  - New file in /Approved folder with type: linkedin_post
  - Manual request to publish approved LinkedIn post
---

# Send Approved LinkedIn Post Skill

## Purpose
Execute approved LinkedIn posts using the browser-mcp integration. This skill handles the final step of publishing content that has been reviewed and approved.

## Workflow

### Step 1: Detect Approved Posts
Monitor `/Approved` folder for files matching:
- Filename pattern: `LINKEDIN_POST_*.md`
- Frontmatter: `type: linkedin_post`
- Status: `pending_approval` or `approved`

### Step 2: Safety Checks
Before posting, verify:
```python
# Check DRY_RUN mode
dry_run = os.getenv('DRY_RUN', 'false').lower() == 'true'

# Read approved post
post_file = read_approved_post()

# Validate content
if not post_file.get('content'):
    log_error("Post content is empty")
    return

# Check for sensitive information
sensitive_keywords = ['password', 'api_key', 'secret', 'private']
if any(keyword in post_file['content'].lower() for keyword in sensitive_keywords):
    log_warning("Potential sensitive information detected - manual review required")
    return
```

### Step 3: Execute Post

#### DRY_RUN Mode (Default for Testing)
```python
if dry_run:
    log_info(f"DRY_RUN: Would post to LinkedIn:")
    log_info(post_content)
    log_info("Set DRY_RUN=false to actually post")
    # Move to Done with dry_run tag
    move_file(post_file, "Done/", add_tag="dry_run")
```

#### Live Mode (Actual Posting)
```python
else:
    try:
        # Call browser-mcp
        result = await mcp_client.call('draft_linkedin_post', {
            'text': post_content,
            'dry_run': False,
            'schedule_time': None  # Post immediately
        })

        if result.success:
            log_info(f"LinkedIn post published successfully")
            log_info(f"Post ID: {result.post_id}")

            # Move to Done
            move_file(post_file, "Done/", add_tag="posted")

            # Update Dashboard
            update_dashboard(
                f"Published LinkedIn post: {post_title[:50]}..."
            )
        else:
            log_error(f"Failed to post: {result.error}")
            # Keep in Approved for retry

    except Exception as e:
        log_error(f"Error posting to LinkedIn: {str(e)}")
        # Keep in Approved for manual posting
```

### Step 4: Update Dashboard
```markdown
## Recent Activity
- [2026-02-16 16:00] Published LinkedIn post about [topic] via browser-mcp
  ⚠️ Manual verification recommended: Check linkedin.com/feed
```

### Step 5: Cleanup
- Move approved file from `/Approved` to `/Done`
- Add metadata: `posted_at`, `post_id`, `status: completed`
- Log summary in Dashboard.md

## Browser-MCP Integration

### Connection
```javascript
// Connect to browser-mcp server
const mcp_client = new MCPClient({
    server: 'browser-linkedin',
    transport: 'stdio'
});

await mcp_client.connect();
```

### Call Tool
```javascript
const result = await mcp_client.call_tool('draft_linkedin_post', {
    text: post_content,
    dry_run: false,
    schedule_time: null
});
```

### Expected Response
```json
{
    "success": true,
    "post_id": "urn:li:activity:1234567890",
    "url": "https://www.linkedin.com/feed/update/urn:li:activity:1234567890",
    "posted_at": "2026-02-16T16:00:00Z",
    "message": "Post published successfully"
}
```

## Error Handling

### Browser Not Logged In
```python
if result.error == "not_logged_in":
    log_warning("LinkedIn session expired")
    log_info("Action required: Run 'node mcp/browser-linkedin/login.js' to re-authenticate")
    # Keep file in Approved
    create_notification("LinkedIn login required")
```

### Rate Limiting
```python
if result.error == "rate_limited":
    log_warning("LinkedIn rate limit reached")
    # Schedule retry in 1 hour
    schedule_retry(post_file, delay_minutes=60)
```

### Network Error
```python
if result.error == "network_error":
    log_error("Network connection failed")
    # Retry up to 3 times
    retry_count = post_file.get('retry_count', 0)
    if retry_count < 3:
        schedule_retry(post_file, delay_minutes=5)
    else:
        log_error("Max retries reached - manual posting required")
```

## Safety Features

### 1. DRY_RUN Default
Always default to DRY_RUN=true for testing. Require explicit opt-in for live posting.

### 2. Manual Verification
After posting, add disclaimer to Dashboard:
```
⚠️ Manual verification recommended: Visit linkedin.com/feed to confirm post appearance
```

### 3. Content Validation
- Check for minimum length (100 words)
- Check for maximum length (300 words)
- Validate hashtags format (#word)
- Ensure no broken links
- Verify no sensitive data

### 4. Rollback Plan
If post fails or has issues:
```python
# Keep original file in Approved
# Log error details
# Create manual action item in Needs_Action
create_action_item(
    title="LinkedIn post failed - manual review needed",
    content=post_content,
    priority="medium"
)
```

## Logging

### Success Log
```
[2026-02-16 16:00:00] INFO: LinkedIn post approved
[2026-02-16 16:00:05] INFO: Calling browser-mcp draft_linkedin_post
[2026-02-16 16:00:10] INFO: Post published successfully
[2026-02-16 16:00:10] INFO: Post ID: urn:li:activity:1234567890
[2026-02-16 16:00:10] INFO: Moved LINKEDIN_POST_20260216_160000.md to Done
[2026-02-16 16:00:10] INFO: Dashboard updated
```

### Error Log
```
[2026-02-16 16:00:00] ERROR: Failed to post to LinkedIn
[2026-02-16 16:00:00] ERROR: Reason: not_logged_in
[2026-02-16 16:00:00] WARN: Manual action required
[2026-02-16 16:00:00] INFO: File kept in Approved for retry
```

## Testing Checklist

Before enabling live posting:
- [ ] Test DRY_RUN mode with sample post
- [ ] Verify browser-mcp connection works
- [ ] Confirm LinkedIn session is active
- [ ] Test error handling (disconnect, rate limit)
- [ ] Verify Dashboard updates correctly
- [ ] Check file movement (Approved → Done)
- [ ] Test with different post lengths
- [ ] Validate hashtag formatting
- [ ] Confirm emoji rendering

## Environment Variables

```bash
# Set in .env or system environment
DRY_RUN=true                    # Default: true (safe mode)
LINKEDIN_SESSION_PATH=secure/linkedin_session/
MCP_SERVER_PATH=mcp/browser-linkedin/index.js
LOG_LEVEL=INFO                  # DEBUG, INFO, WARN, ERROR
```

## Manual Override

If browser-mcp fails, provide manual posting instructions:
```markdown
# Manual LinkedIn Posting Required

The automated posting failed. Please post manually:

1. Go to: https://www.linkedin.com/feed/
2. Click "Start a post"
3. Copy and paste the content below:

---
[POST CONTENT HERE]
---

4. Click "Post"
5. After posting, move this file to /Done manually
```

## Future Enhancements
- [ ] Support scheduled posting (post at specific time)
- [ ] Add image upload capability
- [ ] Support LinkedIn articles (long-form)
- [ ] Track engagement metrics (likes, comments, shares)
- [ ] A/B testing different post versions
- [ ] Auto-reply to comments
