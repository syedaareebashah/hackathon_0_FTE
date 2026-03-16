# CEO Briefing - Quick Start Guide

## Overview
The **Monday Morning CEO Briefing** is the Gold Tier hackathon killer feature - a comprehensive weekly executive summary that analyzes business performance, completed work, bottlenecks, and provides proactive recommendations.

## Installation

No additional dependencies required. Uses existing Python installation.

## Components

1. **audit_logic.py** - Transaction analysis and cost leak detection
2. **generate-ceo-briefing skill** - Automated briefing generation
3. **/Briefings/** - Output directory for weekly briefings

## Quick Start

### Generate Your First Briefing

```bash
# Tell Claude to generate the briefing
"Use generate-ceo-briefing skill to create this week's Monday briefing"
```

Claude will:
1. Read Business_Goals.md for objectives
2. Scan /Done for completed tasks (past 7 days)
3. Analyze /Accounting data for revenue/expenses
4. Detect bottlenecks in /Plans and /Pending_Approval
5. Find cost leaks using subscription patterns
6. Generate comprehensive briefing in /Briefings/

### What You'll Get

**Executive Summary**
- Overall status (Green/Yellow/Red)
- Key highlights and concerns
- Week-over-week performance

**Financial Performance**
- Total revenue and transaction count
- Top revenue sources
- Expenses and net profit
- Month-to-date progress

**Completed Tasks**
- Total count by category
- Priority breakdown
- Notable completions
- Completion velocity

**Bottlenecks & Blockers**
- Severity-ranked issues
- Days delayed
- Impact on business goals
- Specific recommendations

**Cost Leaks**
- Duplicate subscriptions
- High-cost services
- Trial conversions
- Unused services
- Total potential savings

**Proactive Suggestions**
- Immediate actions (this week)
- Strategic opportunities (30 days)
- Risk mitigation
- Creates approval files when needed

**Goal Progress**
- Status for each Business_Goals.md objective
- This week's progress
- On-track assessment
- Next milestones

## Setup Requirements

### 1. Business Goals
Create or update `Business_Goals.md`:
```markdown
---
type: business_goals
quarter: Q1 2026
---

# Business Goals

## Q1 2026 Objectives

1. **Revenue Target:** $50,000
2. **Client Acquisition:** 5 new clients
3. **Product Launch:** Launch MVP by March 31
```

### 2. Accounting Data
Place bank CSV exports in `/Accounting/`:
- Format: Date, Description, Amount
- Or create `Current_Month.md` with transaction list

### 3. Task Tracking
Ensure completed tasks are moved to `/Done/` with proper frontmatter:
```yaml
---
type: email_send
priority: high
completed: 2026-02-17T10:00:00.000Z
---
```

## Test the Audit Logic

```bash
# Test the helper functions
python audit_logic.py
```

This will run test transactions through the analysis pipeline.

## Scheduling

### Weekly Automation
Set up a weekly trigger (Sunday evening or Monday morning):

**Option 1: Manual**
- Every Sunday, tell Claude: "Generate CEO briefing"

**Option 2: Scheduled Reminder**
- Set calendar reminder for Sunday 8 PM
- Run the skill when reminded

**Option 3: Cron Job (Advanced)**
```bash
# Add to crontab (runs Sunday 8 PM)
0 20 * * 0 cd /path/to/vault && claude-cli "Use generate-ceo-briefing skill"
```

## Customization

### Adjust Time Period
Default is 7 days. To change, modify the skill invocation:
"Generate CEO briefing for the past 14 days"

### Add Custom Metrics
Edit `audit_logic.py` to add custom transaction categories or patterns.

### Modify Template
The briefing template is in `Agent_Skills/generate-ceo-briefing/SKILL.md`

## Example Output

```markdown
# Monday Morning CEO Briefing
**Week Ending:** February 17, 2026

## 📊 Executive Summary
**Overall Status:** Green

This week, the business achieved strong revenue growth at $12,500
(+15% vs last week), with 23 completed tasks across all departments.
Successfully closed 2 new client deals and launched LinkedIn campaign.

**Key Highlights:**
- ✅ Revenue up 15% to $12,500
- ✅ 2 new clients onboarded
- ⚠️ Client proposal delayed 5 days
- 💡 Identified $240/year in subscription savings

## 💰 Financial Performance
- **Total Revenue:** $12,500
- **Transaction Count:** 8
- **Net Profit:** $8,750

## 💸 Cost Leaks
**Total Potential Savings:** $240/month

| Type | Service | Monthly Cost | Savings |
|------|---------|--------------|---------|
| Duplicate | Spotify (2 accounts) | $20 | $120/year |
| Unused | Adobe CC | $53 | $636/year |
```

## Proactive Features

The briefing automatically:
- **Flags cost leaks** - Duplicate subscriptions, unused services
- **Identifies bottlenecks** - Delayed tasks affecting goals
- **Creates approval files** - For cost optimizations >$50/month
- **Tracks goal progress** - Links tasks to business objectives
- **Suggests priorities** - Top 3 focus areas for the week

## Troubleshooting

### "No accounting data found"
- Add bank CSV to /Accounting/ folder
- Or create Current_Month.md with transactions

### "No completed tasks"
- Ensure tasks are moved to /Done/ after completion
- Check that files have timestamps in past 7 days

### "Business goals missing"
- Create Business_Goals.md in vault root
- Add at least one objective

### Revenue shows $0
- Check that transactions have positive amounts for income
- Verify CSV format (Date, Description, Amount)

## Best Practices

1. **Run weekly** - Consistency helps track trends
2. **Review on Monday** - Start week with clear priorities
3. **Act on suggestions** - Move approval files to /Approved
4. **Update goals** - Keep Business_Goals.md current
5. **Archive briefings** - Keep history in /Briefings/

## What Makes This a "Hackathon Killer"

This feature demonstrates:
- ✅ **Full-stack integration** - Combines files, data, AI analysis
- ✅ **Business intelligence** - Real financial insights
- ✅ **Proactive automation** - Suggests actions, not just reports
- ✅ **Executive-level output** - Professional, actionable format
- ✅ **Cost optimization** - Identifies real savings opportunities
- ✅ **Goal tracking** - Links daily work to strategic objectives

Most AI assistants just answer questions. This system **runs your business**.

---

*See `Agent_Skills/generate-ceo-briefing/SKILL.md` for full documentation*
