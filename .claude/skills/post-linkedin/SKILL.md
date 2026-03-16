---
name: post-linkedin
description: Use this skill when Business_Goals.md has new objectives, recent activity in Done needs promotion, or scheduler triggers (e.g. weekly). Generate engaging LinkedIn post content (professional, sales-oriented, polite per Company_Handbook.md). Use browser-mcp to draft/schedule the post on LinkedIn (never auto-post without approval). Create /Pending_Approval/LINKEDIN_POST_{timestamp}.md with post text, suggested image/emoji, and "Move to /Approved to post via MCP". After approval, use send-approved-linkedin-post skill to execute. Update Dashboard recent activity.
triggers:
  - Business_Goals.md updated with new objectives
  - Weekly scheduler (e.g., every Monday)
  - Manual request to promote recent work
  - Significant achievements in /Done folder
---

# LinkedIn Auto-Posting Skill

## Purpose
Generate professional LinkedIn posts to promote business objectives, achievements, and recent work. All posts require approval before publishing.

## Workflow

### 1. Content Generation
When triggered, analyze:
- **Business_Goals.md**: Extract current objectives, milestones, value propositions
- **Company_Handbook.md**: Follow tone guidelines (professional, polite, sales-oriented)
- **Done folder**: Recent accomplishments worth promoting
- **Dashboard.md**: Recent activity summary

### 2. Post Structure
Follow this proven LinkedIn format:

```
[HOOK - Attention-grabbing opening]
One sentence that stops the scroll. Ask a question, share a surprising stat, or make a bold statement.

[VALUE - Core message]
2-3 paragraphs explaining:
- What you accomplished/learned
- Why it matters to your audience
- How it solves a problem or creates opportunity

[PROOF - Optional]
- Specific results or metrics
- Client testimonials or feedback
- Before/after comparisons

[CALL TO ACTION]
Clear next step: Comment, DM, visit link, share thoughts, etc.

[HASHTAGS]
3-5 relevant hashtags (max)
```

### 3. Tone Rules
- **Professional but conversational**: Write like you're talking to a colleague
- **Value-first**: Focus on what the audience gains, not just what you did
- **Authentic**: Share real experiences, challenges, and lessons
- **Sales-oriented but subtle**: Educate and inspire, then invite action
- **Polite and respectful**: No aggressive sales tactics or hype

### 4. Length Guidelines
- **Optimal**: 150-250 words
- **Minimum**: 100 words (too short = low engagement)
- **Maximum**: 300 words (too long = people won't read)
- **Line breaks**: Use 1-2 line breaks between paragraphs for readability

### 5. Hashtag Strategy
- Use 3-5 hashtags maximum
- Mix popular (#AI, #Business) with niche (#B2BMarketing, #SaaS)
- Place at the end of the post
- Research trending hashtags in your industry

## Post Examples

### Example 1: Achievement Post
```
Ever wonder how AI can actually save you 10+ hours per week?

Last month, I built an AI employee system that automatically:
✅ Triages emails and drafts responses
✅ Monitors important notifications
✅ Creates action plans for incoming tasks

The result? My inbox went from 50+ unread emails to zero. Every. Single. Day.

Here's what I learned: The best AI tools aren't the ones that do everything. They're the ones that do the boring stuff so you can focus on what matters.

What's one repetitive task you wish AI could handle for you?

#AI #Productivity #Automation #BusinessEfficiency
```

### Example 2: Value/Education Post
```
Most businesses are using AI wrong.

They're trying to replace humans instead of augmenting them.

Here's the shift I made that changed everything:

Instead of asking "What can AI do for me?" I started asking "What do I hate doing that AI could handle?"

The difference is subtle but powerful:
- AI handles repetitive tasks (email triage, scheduling, data entry)
- Humans handle creative work (strategy, relationships, innovation)

This approach increased my team's productivity by 40% without replacing a single person.

The future isn't AI vs. humans. It's AI + humans working together.

What's your take? Drop a comment below.

#ArtificialIntelligence #FutureOfWork #Leadership
```

### Example 3: Milestone Post
```
🎉 Big milestone today!

Our AI employee system just processed its 1,000th email automatically.

But here's what really matters:

That's 1,000 emails that didn't sit in someone's inbox causing stress. 1,000 tasks that got triaged and prioritized instantly. 1,000 opportunities to respond faster to clients.

Small automations compound into massive time savings.

If you're curious about how we built this, DM me. Happy to share what we learned.

#Milestone #AIAutomation #SmallBusiness #Productivity
```

## Implementation Steps

### Step 1: Analyze Context
```python
# Read relevant files
business_goals = read("Business_Goals.md")
handbook = read("Company_Handbook.md")
recent_activity = list_files("Done/", last_7_days=True)
dashboard = read("Dashboard.md")
```

### Step 2: Generate Post Content
- Identify the most compelling story/achievement
- Choose appropriate post structure (achievement, value, milestone)
- Write hook that grabs attention
- Develop 2-3 paragraphs of value
- Add clear CTA
- Select 3-5 relevant hashtags

### Step 3: Create Approval File
```markdown
---
type: linkedin_post
created: 2026-02-16T15:45:00Z
status: pending_approval
source: [Business_Goals.md | Recent Achievement | Weekly Update]
---

# LinkedIn Post - Awaiting Approval

## Post Content
[Generated post text here]

## Metadata
- **Estimated reach**: [Based on typical engagement]
- **Best time to post**: [Suggest optimal posting time]
- **Suggested emoji**: 🚀 💡 ✅ 🎯 [Pick 1-2 relevant]
- **Image suggestion**: [Optional - describe ideal image if needed]

## Approval Instructions
1. Review the post content above
2. Edit if needed (maintain tone and structure)
3. Move this file to `/Approved` folder to publish
4. Or delete this file to cancel

## Notes
[Any context about why this post was generated]
```

### Step 4: Save to Pending_Approval
- Filename: `LINKEDIN_POST_{timestamp}.md`
- Location: `/Pending_Approval/`
- Wait for user to move to `/Approved/`

### Step 5: Log Activity
Update Dashboard.md:
```
- [2026-02-16 15:45] Generated LinkedIn post draft about [topic] - awaiting approval
```

## Browser MCP Integration

### Draft Mode (Default)
```javascript
// Call browser-mcp to draft post
await mcp.call('draft_linkedin_post', {
  text: post_content,
  dry_run: true  // Just preview, don't post
});
```

### Post Mode (After Approval)
```javascript
// Only called by send-approved-linkedin-post skill
await mcp.call('draft_linkedin_post', {
  text: post_content,
  dry_run: false,  // Actually post
  schedule_time: null  // Post immediately
});
```

## Safety Checks
- ✅ Never auto-post without approval
- ✅ Always create approval file first
- ✅ Verify tone matches Company_Handbook.md
- ✅ Check for typos and grammar
- ✅ Ensure CTA is clear and appropriate
- ✅ Validate hashtags are relevant
- ✅ Confirm no sensitive information included

## Error Handling
- If Business_Goals.md missing → Use recent Done activity
- If no recent activity → Generate value/education post
- If Company_Handbook.md missing → Use default professional tone
- If browser-mcp fails → Log error, keep approval file for manual posting

## Scheduling Recommendations
- **Best days**: Tuesday, Wednesday, Thursday
- **Best times**: 8-10 AM, 12-1 PM, 5-6 PM (local timezone)
- **Frequency**: 2-3 posts per week maximum
- **Avoid**: Weekends, late nights, holidays

## Success Metrics
Track in Dashboard.md:
- Posts generated
- Posts approved
- Posts published
- Estimated reach (if available from LinkedIn)

## Future Enhancements
- [ ] A/B test different hooks
- [ ] Analyze engagement patterns
- [ ] Auto-suggest optimal posting times
- [ ] Generate image suggestions with AI
- [ ] Multi-platform posting (Twitter, Facebook)
