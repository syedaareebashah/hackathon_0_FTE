---
name: generate-ceo-briefing
description: Use weekly (Sundays) or on request for Monday briefing. Read Business_Goals.md, scan /Done for week (timestamps), read /Accounting/Current_Month.md or bank CSVs. Calculate revenue (sum positive transactions), list completed tasks, find bottlenecks (delayed tasks from Plans/Done), flag cost leaks (unused subscriptions using patterns - Netflix, Spotify, Adobe, etc.). Generate /Briefings/YYYY-MM-DD_Monday_Briefing.md matching hackathon template - Executive Summary, Revenue, Completed Tasks, Bottlenecks table, Proactive Suggestions (with Pending_Approval if action needed). Use audit_logic.py helper.
---

# Generate CEO Briefing Skill

## Purpose
This is the **Gold Tier Hackathon Killer Feature** - a comprehensive Monday morning executive briefing that provides the CEO with a complete snapshot of business performance, completed work, bottlenecks, and proactive recommendations.

## When to Use
- **Weekly**: Every Sunday evening or Monday morning
- **On Request**: When CEO asks for current status
- **After Major Milestones**: Following significant project completions
- **Before Board Meetings**: To prepare executive summary

## Prerequisites
- Business_Goals.md exists with current objectives
- /Done folder contains completed tasks from the week
- /Accounting/Current_Month.md or bank CSV files available
- audit_logic.py helper script in vault root

## Process Flow

### 1. Data Collection Phase

**Business Goals**
- Read Business_Goals.md
- Extract current quarter objectives
- Identify key metrics and targets

**Completed Tasks**
- Scan /Done folder for files from past 7 days
- Parse frontmatter for task metadata (type, priority, completion date)
- Group by category (email, whatsapp, linkedin, plans, etc.)
- Calculate completion metrics

**Financial Data**
- Read /Accounting/Current_Month.md if exists
- Parse bank CSV files in /Accounting/ folder
- Use audit_logic.py to analyze transactions
- Calculate revenue, expenses, and trends

**Bottleneck Analysis**
- Scan /Plans folder for delayed tasks
- Check /In_Progress for stalled items
- Identify tasks in /Pending_Approval for >3 days
- Cross-reference with Business_Goals for impact

**Cost Leak Detection**
- Use audit_logic.py subscription patterns
- Detect recurring charges
- Flag duplicate subscriptions
- Identify unused services

### 2. Analysis Phase

**Revenue Calculation**
```python
import sys
sys.path.append('.')
from audit_logic import calculate_revenue, parse_csv_transactions

# Parse transactions
transactions = parse_csv_transactions('/Accounting/bank_export.csv')

# Calculate revenue
revenue_data = calculate_revenue(transactions)
total_revenue = revenue_data['total_revenue']
transaction_count = revenue_data['transaction_count']
```

**Task Completion Rate**
- Count tasks completed this week
- Compare to previous week
- Calculate completion velocity
- Identify high-performing areas

**Bottleneck Severity**
- Categorize by impact (High/Medium/Low)
- Estimate delay in days
- Link to affected business goals
- Suggest mitigation strategies

**Cost Optimization**
```python
from audit_logic import detect_subscriptions, find_cost_leaks

subscriptions = detect_subscriptions(transactions)
cost_leaks = find_cost_leaks(transactions, subscriptions)
```

### 3. Briefing Generation

Create `/Briefings/YYYY-MM-DD_Monday_Briefing.md` with the following structure:

## Briefing Template

```markdown
---
type: ceo_briefing
date: YYYY-MM-DD
week_ending: YYYY-MM-DD
generated: YYYY-MM-DDTHH:MM:SS.sssZ
---

# Monday Morning CEO Briefing
**Week Ending:** [Date]
**Generated:** [Timestamp]

---

## 📊 Executive Summary

**Overall Status:** [Green/Yellow/Red]

This week, the business [achieved/progressed toward/faced challenges with] key objectives. Revenue was [up/down/flat] at $[amount], with [number] completed tasks across all departments. [1-2 sentence highlight of biggest win or concern].

**Key Highlights:**
- ✅ [Major achievement 1]
- ✅ [Major achievement 2]
- ⚠️ [Key concern or bottleneck]
- 💡 [Proactive opportunity identified]

---

## 💰 Financial Performance

### Revenue
- **Total Revenue:** $[amount]
- **Transaction Count:** [number]
- **Average Transaction:** $[amount]
- **Largest Deal:** $[amount]

**Week-over-Week:** [+/-X%]
**Month-to-Date:** $[amount] ([X%] of monthly target)

### Top Revenue Sources
1. [Client/Source] - $[amount]
2. [Client/Source] - $[amount]
3. [Client/Source] - $[amount]

### Expenses
- **Total Expenses:** $[amount]
- **Recurring Costs:** $[amount]
- **One-time Costs:** $[amount]

**Net Profit:** $[revenue - expenses]

---

## ✅ Completed Tasks

**Total Completed:** [number] tasks

### By Category
| Category | Count | Priority Breakdown |
|----------|-------|-------------------|
| Email Responses | [X] | High: [X], Medium: [X], Low: [X] |
| WhatsApp Messages | [X] | High: [X], Medium: [X], Low: [X] |
| LinkedIn Posts | [X] | High: [X], Medium: [X], Low: [X] |
| Plans Executed | [X] | High: [X], Medium: [X], Low: [X] |
| Other | [X] | High: [X], Medium: [X], Low: [X] |

### Notable Completions
- **[Task Title]** - [Brief description, impact on business goals]
- **[Task Title]** - [Brief description, impact on business goals]
- **[Task Title]** - [Brief description, impact on business goals]

**Completion Velocity:** [X] tasks/day (vs [Y] last week)

---

## 🚧 Bottlenecks & Blockers

| Issue | Severity | Days Delayed | Impact | Affected Goal |
|-------|----------|--------------|--------|---------------|
| [Description] | High | [X] days | [Revenue/Timeline/Quality] | [Goal from Business_Goals.md] |
| [Description] | Medium | [X] days | [Revenue/Timeline/Quality] | [Goal from Business_Goals.md] |
| [Description] | Low | [X] days | [Revenue/Timeline/Quality] | [Goal from Business_Goals.md] |

### Detailed Analysis

**High Priority Bottlenecks:**
1. **[Issue Title]**
   - **Status:** Blocked for [X] days
   - **Root Cause:** [Analysis]
   - **Impact:** [Specific business impact]
   - **Recommendation:** [Specific action to unblock]

**Medium Priority Bottlenecks:**
1. **[Issue Title]**
   - **Status:** Delayed [X] days
   - **Impact:** [Business impact]
   - **Recommendation:** [Action]

---

## 💸 Cost Leaks & Optimization Opportunities

**Total Potential Savings:** $[amount]/month

### Detected Issues

| Type | Service/Item | Monthly Cost | Recommendation | Potential Savings |
|------|--------------|--------------|----------------|-------------------|
| Duplicate Subscription | [Service names] | $[amount] | Consolidate to single service | $[amount] |
| High-Cost Subscription | [Service] | $[amount] | Review usage/alternatives | $[amount] |
| Trial Conversion | [Service] | $[amount] | Cancel if not needed | $[amount] |
| Unused Service | [Service] | $[amount] | Cancel subscription | $[amount] |

### Subscription Audit
**Active Subscriptions:** [number]
**Total Monthly Cost:** $[amount]

**By Category:**
- Streaming: $[amount] ([X] services)
- Software: $[amount] ([X] services)
- Cloud/Infrastructure: $[amount] ([X] services)
- SaaS Tools: $[amount] ([X] services)

---

## 💡 Proactive Suggestions

### Immediate Actions (This Week)
1. **[Action Title]**
   - **Why:** [Business rationale]
   - **Expected Impact:** [Quantified benefit]
   - **Effort:** [Low/Medium/High]
   - **Owner:** [Suggested owner or "Needs Assignment"]
   - **Status:** [Approval file created in /Pending_Approval if needed]

2. **[Action Title]**
   - **Why:** [Business rationale]
   - **Expected Impact:** [Quantified benefit]
   - **Effort:** [Low/Medium/High]

### Strategic Opportunities (Next 30 Days)
1. **[Opportunity Title]**
   - **Description:** [What and why]
   - **Potential Value:** $[amount] or [other metric]
   - **Requirements:** [What's needed to pursue]

2. **[Opportunity Title]**
   - **Description:** [What and why]
   - **Potential Value:** [Metric]

### Risk Mitigation
1. **[Risk Title]**
   - **Probability:** [High/Medium/Low]
   - **Impact:** [High/Medium/Low]
   - **Mitigation:** [Recommended action]

---

## 📈 Progress Toward Business Goals

[For each goal in Business_Goals.md:]

### Goal: [Goal Title]
- **Target:** [Specific target from Business_Goals.md]
- **Current Status:** [X%] complete
- **This Week's Progress:** [Specific accomplishments]
- **On Track:** [Yes/No/At Risk]
- **Next Milestone:** [What's next]

---

## 🎯 Recommended Focus for This Week

Based on the analysis above, here are the top 3 priorities:

1. **[Priority 1]** - [Why this matters most]
2. **[Priority 2]** - [Why this is important]
3. **[Priority 3]** - [Why this should be addressed]

---

## 📎 Appendix

### Data Sources
- Business Goals: Business_Goals.md (last updated: [date])
- Completed Tasks: /Done folder ([X] files analyzed)
- Financial Data: /Accounting/[source] ([date range])
- Bottleneck Analysis: /Plans, /In_Progress, /Pending_Approval

### Methodology
- Revenue calculated from positive transactions in accounting data
- Tasks counted from /Done folder with timestamps in past 7 days
- Bottlenecks identified from tasks delayed >3 days vs planned completion
- Cost leaks detected using audit_logic.py pattern matching

### Notes
[Any caveats, data quality issues, or special circumstances]

---

*Generated by AI Employee Vault - CEO Briefing System*
*Next briefing scheduled for: [Next Monday's date]*
```

---

## Implementation Details

### File Scanning Logic

**Completed Tasks (Past 7 Days)**
```python
from datetime import datetime, timedelta
import os
import frontmatter

def scan_completed_tasks(days=7):
    done_dir = './Done'
    cutoff_date = datetime.now() - timedelta(days=days)
    completed_tasks = []

    for filename in os.listdir(done_dir):
        filepath = os.path.join(done_dir, filename)

        # Check file modification time
        mtime = datetime.fromtimestamp(os.path.getmtime(filepath))

        if mtime >= cutoff_date:
            # Parse frontmatter
            with open(filepath, 'r', encoding='utf-8') as f:
                post = frontmatter.load(f)
                completed_tasks.append({
                    'filename': filename,
                    'type': post.get('type', 'unknown'),
                    'priority': post.get('priority', 'medium'),
                    'completed_date': mtime.isoformat(),
                    'content': post.content
                })

    return completed_tasks
```

**Bottleneck Detection**
```python
def find_bottlenecks():
    bottlenecks = []

    # Check Plans folder for delayed tasks
    plans_dir = './Plans'
    for filename in os.listdir(plans_dir):
        filepath = os.path.join(plans_dir, filename)

        with open(filepath, 'r', encoding='utf-8') as f:
            post = frontmatter.load(f)
            created = post.get('created')
            due_date = post.get('due_date')

            if due_date:
                due = datetime.fromisoformat(due_date)
                if datetime.now() > due:
                    days_delayed = (datetime.now() - due).days
                    bottlenecks.append({
                        'title': filename,
                        'days_delayed': days_delayed,
                        'severity': 'high' if days_delayed > 7 else 'medium',
                        'type': 'delayed_plan'
                    })

    # Check Pending_Approval for stale items
    pending_dir = './Pending_Approval'
    for filename in os.listdir(pending_dir):
        filepath = os.path.join(pending_dir, filename)
        mtime = datetime.fromtimestamp(os.path.getmtime(filepath))
        days_pending = (datetime.now() - mtime).days

        if days_pending > 3:
            bottlenecks.append({
                'title': filename,
                'days_delayed': days_pending,
                'severity': 'medium' if days_pending > 7 else 'low',
                'type': 'pending_approval'
            })

    return bottlenecks
```

### Tone and Style Guidelines

**Professional & Proactive**
- Use clear, executive-level language
- Focus on actionable insights, not just data
- Quantify everything possible ($, %, days, etc.)
- Be honest about problems but solution-oriented
- Highlight wins but don't sugarcoat issues

**Good Examples:**
- ✅ "Revenue increased 15% to $12,500, driven by 3 new client payments"
- ✅ "Client onboarding delayed 5 days due to missing documentation - recommend automated checklist"
- ✅ "Duplicate Spotify subscriptions costing $20/month - consolidate to save $240/year"

**Bad Examples:**
- ❌ "Things went well this week"
- ❌ "Some tasks were completed"
- ❌ "There might be some issues"

### Proactive Suggestions Logic

**When to Create Pending_Approval Files:**
- Cost optimization requiring cancellation (>$50/month savings)
- New business opportunity requiring investment
- Process change affecting multiple stakeholders
- Risk mitigation requiring immediate action

**Example Approval File:**
```markdown
---
type: cost_optimization
action: cancel_subscription
service: Adobe Creative Cloud
monthly_savings: 52.99
annual_savings: 635.88
created: 2026-02-17T10:00:00.000Z
requires_approval: true
---

## Recommendation

Cancel Adobe Creative Cloud subscription ($52.99/month).

## Rationale

- No usage detected in past 60 days
- Team using Canva for design needs
- Annual savings: $635.88

## Impact

- Immediate: Lose access to Adobe tools
- Mitigation: Canva Pro covers 90% of use cases
- Risk: Low (can resubscribe if needed)

## Action Required

Move to /Approved to proceed with cancellation.
```

---

## Success Metrics

The briefing should enable the CEO to:
- ✅ Understand business performance in <5 minutes
- ✅ Identify top 3 priorities for the week
- ✅ Make data-driven decisions on cost optimization
- ✅ Unblock delayed projects proactively
- ✅ Track progress toward strategic goals

---

## Error Handling

### Missing Data
- If Business_Goals.md missing: Note in briefing, suggest creating it
- If no accounting data: Show "N/A" for financial metrics, recommend setup
- If /Done folder empty: Note low activity, investigate

### Data Quality Issues
- Transactions without dates: Use file modification time
- Malformed frontmatter: Skip file, log error
- Incomplete business goals: Work with available data

---

## Scheduling

**Recommended Schedule:**
- Generate: Sunday 8 PM or Monday 6 AM
- Review: Monday morning
- Action: Throughout the week

**Automation:**
- Can be triggered by cron job or scheduler
- Should run automatically every Sunday
- Manual trigger available via skill invocation
