---
name: triage-email
description: Core skill for processing EMAIL_*.md files from Gmail watcher in /Needs_Action. Analyze sender, subject, content. Determine priority and intent. Create Plan.md in /Plans with checkbox steps. Suggest polite reply draft (follow Company_Handbook.md tone). If action requires sending email, payment mention, new contact, or bulk: create /Pending_Approval/EMAIL_ACTION_{id}.md with clear approval instructions ("Move to /Approved to send via MCP"). After triage, move original EMAIL file to /Done or /In_Progress. Update Dashboard.md recent activity section. Log summary.
---

# Triage Email Skill

## Purpose
This skill processes incoming email notifications from the Gmail watcher and determines the appropriate action to take based on the email content, sender, and priority.

## Process Flow

1. **Identify Email Files**: Scan `/Needs_Action/` for files matching `EMAIL_*.md`
2. **Analyze Content**: Extract sender, subject, content, and determine intent
3. **Classify Priority**: Based on keywords and sender reputation
4. **Generate Response Plan**: Create appropriate action plan in `/Plans/`
5. **Handle Special Cases**: Route to approval system when needed
6. **Update Status**: Move processed files to appropriate folders

## Priority Classification Rules

### High Priority Indicators:
- Keywords: "urgent", "asap", "immediately", "critical", "emergency"
- Financial: "invoice", "payment", "overdue", "due today"
- Time-sensitive: "deadline", "meeting", "action required"

### Medium Priority Indicators:
- "important", "follow up", "remind", "schedule"
- Business: "proposal", "request", "project"

### Low Priority:
- Standard correspondence without urgency indicators

## Intent Recognition

### Financial/Payment Related:
- Keywords: "invoice", "payment", "bill", "cost", "expense", "budget"
- Action: Require approval before processing

### Meeting/Calendar Related:
- Keywords: "meeting", "appointment", "schedule", "calendar", "event"
- Action: Check calendar and respond appropriately

### Customer Inquiry:
- Keywords: "question", "help", "support", "problem", "issue"
- Action: Generate helpful response following Company_Handbook tone

### New Contact/Introduction:
- Keywords: "introduce", "meet", "connect", "network", "partner"
- Action: Create contact record and respond professionally

## Approval Triggers

Automatically create approval request when email contains:
- Payment/invoice requests
- Contract/agreement mentions
- New vendor/partner discussions
- Bulk email campaigns
- Sensitive company information requests

## Action Plan Generation

For each email, create a Plan.md in `/Plans/` with:
1. Summary of email content and intent
2. Priority level and reason
3. Specific action steps as checkboxes
4. Draft response (following Company_Handbook tone)
5. Estimated time to complete

## MCP Integration

When action requires sending email, create file in `/Pending_Approval/`:
- Format: `EMAIL_ACTION_{message_id}.md`
- Include: Original email details, proposed response, reason for approval
- Instructions: "Move to /Approved to send via MCP"

## File Management

After processing:
- Successful routine emails → `/Done/`
- Complex emails requiring follow-up → `/In_Progress/`
- Emails needing approval → `/Pending_Approval/` (original stays in Needs_Action until approved)

## Dashboard Updates

Log summary in Dashboard.md:
- Email processed count
- Types of emails handled
- Pending approvals
- Recent activities

## Error Handling

- If unable to determine intent, flag for manual review
- If file parsing fails, move to `/Errors/` with error details
- Continue processing other emails even if one fails

## Company Handbook Compliance

All generated responses must follow:
- Professional tone guidelines
- Signature requirements
- Confidentiality protocols
- Escalation procedures for sensitive topics