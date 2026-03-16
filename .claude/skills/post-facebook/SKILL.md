---
name: post-facebook
description: Generate and post content to Facebook with approval workflow
---

# Post to Facebook Skill

## Purpose
Generate professional Facebook posts based on business goals and recent activity, then submit for approval before posting.

## When to Use
- User explicitly requests Facebook post
- Weekly social media scheduler triggers
- Business milestone achieved
- New product/service announcement

## Process Flow

### 1. Content Generation
- Read `Business_Goals.md` for current objectives
- Scan `/Done` folder for recent achievements
- Check `Dashboard.md` for activity highlights
- Generate engaging Facebook post (no character limit, but aim for 100-300 words)

### 2. Post Guidelines
**Tone:** Professional, friendly, engaging
**Format:**
- Opening hook (question or statement)
- Main content (achievement, update, insight)
- Call to action (optional)
- Relevant hashtags (2-5)
- Emoji usage (moderate, professional)

**Topics:**
- Business achievements
- Industry insights
- Team updates
- Product launches
- Customer success stories

### 3. Approval Workflow
Create file in `/Pending_Approval/FACEBOOK_POST_{timestamp}.md`:

```markdown
---
type: facebook_post
created: YYYY-MM-DD HH:MM:SS
status: pending
---

# Facebook Post - [Topic]

## Post Content
[Generated post text]

## Metadata
- Character count: XXX
- Hashtags: #tag1 #tag2
- Estimated reach: [based on typical engagement]

## Risk Assessment
- Sensitive content: No
- Requires legal review: No
- Brand alignment: Yes

## Action Required
Move this file to `/Approved` to post via MCP, or `/Rejected` to cancel.

**DRY_RUN:** Set to false in .claude.json to enable live posting.
```

### 4. Execution (After Approval)
When file moved to `/Approved`:
- Invoke `draft_facebook_post` MCP tool
- Log result to `/Logs/YYYY-MM-DD_facebook.log`
- Move approval file to `/Done`
- Update Dashboard with post activity

## Safety Checks
- ✅ No sensitive information (passwords, API keys, personal data)
- ✅ No controversial topics (politics, religion)
- ✅ Brand-aligned messaging
- ✅ Proper grammar and spelling
- ✅ DRY_RUN mode by default

## File Format Expectations
**Input:** None (generates from Business_Goals.md and recent activity)
**Output:** `/Pending_Approval/FACEBOOK_POST_{timestamp}.md`

## Success Criteria
- Post generated and saved to Pending_Approval
- Content is engaging and professional
- Follows brand guidelines from Company_Handbook.md
- Includes appropriate hashtags and formatting

## Failure Paths
- **No recent activity:** Generate generic motivational post
- **Business_Goals.md missing:** Use fallback topics
- **MCP error:** Log error, keep in Pending_Approval for retry

## Example Post
```
🚀 Exciting milestone! Our AI Employee system just processed its 100th task autonomously.

From email triage to WhatsApp responses, we're seeing 5+ hours saved per week through intelligent automation. The future of work is here, and it's collaborative.

What tasks would you automate first in your business?

#AIAutomation #ProductivityTools #BusinessEfficiency #TechInnovation
```

## Related Skills
- `post-instagram` - Similar workflow for Instagram
- `post-twitter` - Similar workflow for Twitter/X
- `generate-social-summary` - Weekly social media analytics
- `send-approved-facebook-post` - Executes approved posts

## Notes
- Facebook has no character limit, but shorter posts (100-300 words) perform better
- Use 2-5 hashtags maximum
- Include emoji sparingly for engagement
- Post during business hours for better reach (9 AM - 5 PM local time)
