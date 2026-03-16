---
name: post-instagram
description: Generate and post visual content to Instagram with approval workflow
---

# Post to Instagram Skill

## Purpose
Generate engaging Instagram posts with captions and optional images, then submit for approval before posting.

## When to Use
- User explicitly requests Instagram post
- Weekly social media scheduler triggers
- Visual content available (product photos, infographics)
- Behind-the-scenes content opportunity

## Process Flow

### 1. Content Generation
- Read `Business_Goals.md` for current objectives
- Scan `/Done` folder for recent achievements
- Check for images in `/Inbox` or specified path
- Generate engaging caption (2,200 character limit)

### 2. Post Guidelines
**Tone:** Visual-first, inspirational, authentic
**Format:**
- Opening line (hook)
- Main caption (story, insight, update)
- Line breaks for readability
- Call to action
- Hashtags (10-30 recommended)
- Emoji usage (encouraged for personality)

**Topics:**
- Visual achievements
- Behind-the-scenes
- Product showcases
- Team culture
- Customer testimonials
- Industry tips

### 3. Image Requirements
**Formats:** JPG, PNG
**Dimensions:** 1080x1080 (square), 1080x1350 (portrait), 1080x566 (landscape)
**Size:** < 30 MB
**Note:** If no image provided, suggest stock image or create text-based graphic

### 4. Approval Workflow
Create file in `/Pending_Approval/INSTAGRAM_POST_{timestamp}.md`:

```markdown
---
type: instagram_post
created: YYYY-MM-DD HH:MM:SS
status: pending
image_path: /path/to/image.jpg (optional)
---

# Instagram Post - [Topic]

## Caption
[Generated caption with line breaks and emoji]

## Image
- Path: /path/to/image.jpg
- Dimensions: 1080x1080
- Description: [Brief description of image]

## Hashtags
#hashtag1 #hashtag2 #hashtag3 #hashtag4 #hashtag5
#hashtag6 #hashtag7 #hashtag8 #hashtag9 #hashtag10

## Metadata
- Character count: XXX / 2,200
- Hashtag count: XX
- Estimated reach: [based on typical engagement]

## Risk Assessment
- Sensitive content: No
- Image rights verified: Yes
- Brand alignment: Yes

## Action Required
Move this file to `/Approved` to post via MCP, or `/Rejected` to cancel.

**DRY_RUN:** Set to false in .claude.json to enable live posting.
```

### 5. Execution (After Approval)
When file moved to `/Approved`:
- Invoke `draft_instagram_post` MCP tool with caption and image_path
- Log result to `/Logs/YYYY-MM-DD_instagram.log`
- Move approval file to `/Done`
- Update Dashboard with post activity

## Safety Checks
- ✅ Image rights verified (own content or licensed)
- ✅ No sensitive information visible in images
- ✅ Caption is appropriate and brand-aligned
- ✅ Hashtags are relevant and not banned
- ✅ DRY_RUN mode by default

## File Format Expectations
**Input:** Optional image path from `/Inbox` or user-specified
**Output:** `/Pending_Approval/INSTAGRAM_POST_{timestamp}.md`

## Success Criteria
- Caption generated and saved to Pending_Approval
- Image path validated (if provided)
- Content is visually engaging and on-brand
- Includes 10-30 relevant hashtags
- Follows Instagram best practices

## Failure Paths
- **No image available:** Suggest text-based post or stock image
- **Image wrong format:** Provide conversion instructions
- **Caption too long:** Trim to 2,200 characters
- **MCP error:** Log error, keep in Pending_Approval for retry

## Example Post
```
✨ Automation in action! ✨

Our AI Employee just hit a major milestone - 100 tasks completed autonomously. From triaging emails to drafting WhatsApp replies, we're saving 5+ hours every week.

The best part? It learns and improves with every interaction. This is what the future of work looks like: humans and AI working together seamlessly.

What would you automate in your workflow? Drop a comment below! 👇

.
.
.
#AIAutomation #ProductivityHacks #TechInnovation #FutureOfWork #BusinessAutomation #AITools #WorkSmarter #DigitalTransformation #StartupLife #TechEntrepreneur #AIForBusiness #AutomationTools #ProductivityTools #BusinessEfficiency #Innovation
```

## Related Skills
- `post-facebook` - Similar workflow for Facebook
- `post-twitter` - Similar workflow for Twitter/X
- `generate-social-summary` - Weekly social media analytics
- `send-approved-instagram-post` - Executes approved posts

## Notes
- Instagram is visual-first: always prioritize image quality
- Use 10-30 hashtags for maximum reach
- Post during peak hours (12 PM - 3 PM, 7 PM - 9 PM local time)
- Stories and Reels have higher engagement than feed posts
- Line breaks improve readability (use . or emoji on blank lines)
