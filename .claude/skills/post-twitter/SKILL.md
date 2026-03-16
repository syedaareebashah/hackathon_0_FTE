---
name: post-twitter
description: Generate and post short-form content to Twitter/X with approval workflow
---

# Post to Twitter/X Skill

## Purpose
Generate concise, engaging tweets based on business goals and recent activity, then submit for approval before posting.

## When to Use
- User explicitly requests Twitter/X post
- Weekly social media scheduler triggers
- Quick updates or announcements
- Industry commentary or insights
- Engagement with trending topics

## Process Flow

### 1. Content Generation
- Read `Business_Goals.md` for current objectives
- Scan `/Done` folder for recent achievements
- Check trending topics (if applicable)
- Generate concise tweet (280 character limit)

### 2. Post Guidelines
**Tone:** Concise, punchy, conversational
**Format:**
- Hook (first 10 words are critical)
- Main message (clear and direct)
- Call to action or question (optional)
- Hashtags (1-3 maximum)
- Emoji usage (1-2 for personality)

**Topics:**
- Quick wins and achievements
- Industry insights
- Hot takes (professional)
- Tips and tricks
- Engagement questions
- Thread starters

### 3. Character Limit
**Maximum:** 280 characters (including spaces, hashtags, emoji)
**Optimal:** 240-270 characters (leaves room for retweets with comments)

### 4. Approval Workflow
Create file in `/Pending_Approval/TWITTER_POST_{timestamp}.md`:

```markdown
---
type: twitter_post
created: YYYY-MM-DD HH:MM:SS
status: pending
---

# Twitter/X Post - [Topic]

## Tweet Content
[Generated tweet text]

## Metadata
- Character count: XXX / 280
- Remaining chars: XX
- Hashtags: #tag1 #tag2
- Estimated impressions: [based on typical engagement]

## Thread (Optional)
If this is part of a thread, list additional tweets:
1. [First tweet - above]
2. [Second tweet - 280 chars]
3. [Third tweet - 280 chars]

## Risk Assessment
- Sensitive content: No
- Controversial: No
- Brand alignment: Yes

## Action Required
Move this file to `/Approved` to post via MCP, or `/Rejected` to cancel.

**DRY_RUN:** Set to false in .claude.json to enable live posting.
```

### 5. Execution (After Approval)
When file moved to `/Approved`:
- Invoke `draft_twitter_post` MCP tool
- Log result to `/Logs/YYYY-MM-DD_twitter.log`
- Move approval file to `/Done`
- Update Dashboard with post activity

## Safety Checks
- ✅ Under 280 character limit
- ✅ No sensitive information
- ✅ No controversial statements
- ✅ Brand-aligned messaging
- ✅ Proper grammar and spelling
- ✅ DRY_RUN mode by default

## File Format Expectations
**Input:** None (generates from Business_Goals.md and recent activity)
**Output:** `/Pending_Approval/TWITTER_POST_{timestamp}.md`

## Success Criteria
- Tweet generated and saved to Pending_Approval
- Under 280 character limit
- Content is engaging and concise
- Includes 1-3 relevant hashtags
- Follows Twitter best practices

## Failure Paths
- **Over character limit:** Trim or split into thread
- **No recent activity:** Generate generic insight or tip
- **Business_Goals.md missing:** Use fallback topics
- **MCP error:** Log error, keep in Pending_Approval for retry

## Example Tweets

### Single Tweet
```
🚀 Just hit 100 automated tasks! Our AI Employee is saving us 5+ hours/week on email triage and WhatsApp responses.

The future of work isn't replacing humans—it's augmenting them.

#AIAutomation #ProductivityTools
```
(Character count: 234 / 280)

### Thread Starter
```
🧵 3 lessons from building an AI Employee system:

1. Start small - automate one task at a time
2. Human approval is non-negotiable for sensitive actions
3. The ROI shows up faster than you think

Thread 👇

#AIAutomation #TechStartup
```

## Twitter-Specific Tips
- **Timing:** Post during business hours (9 AM - 5 PM) or evening (7 PM - 9 PM)
- **Hashtags:** Use 1-3 maximum (more looks spammy)
- **Threads:** Break longer content into 3-5 tweet threads
- **Engagement:** Ask questions to drive replies
- **Retweets:** Engage with industry leaders for visibility
- **Media:** Tweets with images get 150% more engagement

## Related Skills
- `post-facebook` - Similar workflow for Facebook
- `post-instagram` - Similar workflow for Instagram
- `generate-social-summary` - Weekly social media analytics
- `send-approved-twitter-post` - Executes approved posts

## Notes
- Twitter/X is fast-paced: post 1-3 times per day for best results
- Threads perform better than single tweets for complex topics
- Engagement (replies, retweets) matters more than followers
- Use Twitter Analytics to track what works
- Avoid hashtag stuffing (looks unprofessional)
