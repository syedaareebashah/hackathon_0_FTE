---
name: process-whatsapp-message
description: Use for WHATSAPP_*.md files in /Needs_Action from WhatsApp watcher. Analyze message content, sender, priority. Create Plan.md in /Plans with checkboxes. Draft polite reply if needed (follow Company_Handbook.md tone - polite, professional, Urdu/English mix if appropriate). If reply/send required, create /Pending_Approval/WHATSAPP_ACTION_{id}.md with text and "Move to /Approved to send via MCP". Move original to /Done after processing. Update Dashboard.
---

# Process WhatsApp Message Skill

## Purpose
This skill processes incoming WhatsApp messages that have been flagged by the WhatsApp watcher as urgent or requiring action. It analyzes the message, creates action plans, and drafts appropriate replies following company communication standards.

## Prerequisites
- WhatsApp message file exists in `/Needs_Action/` folder
- File has proper metadata: `type: whatsapp`
- Company_Handbook.md exists for tone/style guidance

## Process Flow

1. **Scan Needs_Action Folder**: Look for files matching `WHATSAPP_*.md`
2. **Parse Message Data**: Extract sender, message content, priority, timestamp
3. **Analyze Content**: Determine message intent and required actions
4. **Create Action Plan**: Generate Plan.md in `/Plans/` with specific tasks
5. **Draft Reply (if needed)**: Create polite, professional response following handbook tone
6. **Create Approval File**: If reply needed, create file in `/Pending_Approval/`
7. **Move Original**: Move processed message to `/Done/`
8. **Update Dashboard**: Record the action in Dashboard.md

## File Format Expectations

WhatsApp message files from watcher contain:
```yaml
---
type: whatsapp
from: Contact Name or Number
received: 2026-02-17T10:30:00.000Z
priority: high    # or medium
status: pending
---

## Message Content

[Original WhatsApp message text]

## Suggested Actions

- [ ] Reply
- [ ] Flag
```

## Priority Rules

### High Priority (Immediate Action)
Messages containing keywords:
- "urgent"
- "payment"
- "urgent payment"
- "asap"
- "invoice" (if combined with urgent/payment)

Actions:
- Create detailed action plan within 5 minutes
- Draft reply immediately
- Flag for human review if payment > $100

### Medium Priority (Standard Processing)
Messages containing:
- "invoice" (general)
- "help"
- General inquiries

Actions:
- Create action plan
- Draft reply if straightforward
- Can wait for batch processing

## Reply Drafting Guidelines

### Tone and Style (from Company_Handbook.md)
- Always be polite, professional, and helpful
- Use Urdu/English mix when appropriate for Pakistani clients
- Keep responses concise but warm
- Acknowledge urgency when present

### Reply Examples

**Payment/Invoice Request (Urdu/English mix):**
```
Salam! Thanks for reaching out. Invoice bhej raha hoon aap ko email par.
Payment details bhi included hain. Agar koi question ho to please let me know.

Best regards,
[Your Company]
```

**Urgent Help Request (English):**
```
Hi! Thanks for contacting us. I understand this is urgent.
Let me look into this right away and get back to you within the hour.

Best regards,
[Your Company]
```

**General Inquiry (Professional):**
```
Hello! Thank you for your message. I'd be happy to help you with that.
[Specific response to their question]

Please let me know if you need anything else.

Best regards,
[Your Company]
```

**Payment Confirmation (Urdu/English):**
```
Payment received, thank you! Receipt aap ko email kar di hai.
Agar kuch aur chahiye to please batayein.

Best regards,
[Your Company]
```

## Action Plan Creation

Create `/Plans/WHATSAPP_PLAN_{id}.md`:

```markdown
---
type: action_plan
source: whatsapp
from: [Contact Name]
priority: [high/medium]
created: [ISO timestamp]
---

# WhatsApp Message Action Plan

## Message Summary
[Brief summary of the message]

## Required Actions
- [ ] Review message content
- [ ] Check payment amount (if applicable)
- [ ] Draft reply
- [ ] Get approval for reply
- [ ] Send reply via WhatsApp MCP
- [ ] Update customer records
- [ ] Log interaction

## Priority Notes
[Any urgent considerations or flags]

## Draft Reply
[Include drafted reply here]
```

## Approval File Creation

If reply is needed, create `/Pending_Approval/WHATSAPP_ACTION_{id}.md`:

```yaml
---
type: whatsapp_send
to_chat: Contact Name or Number
from_file: /Needs_Action/WHATSAPP_{id}.md
priority: high
created: 2026-02-17T10:30:00.000Z
requires_approval: true
---

## Drafted Reply

[Reply text here]

## Original Message

[Original message for context]

## Instructions

Move this file to /Approved to send via WhatsApp MCP.
Move to /Rejected to cancel.
```

## Safety Checks

### Payment Flags
- ANY payment > $100 → Flag for human approval
- New recipient → Flag for verification
- Unusual payment request → Flag as potential fraud

### Sensitive Content
- Never auto-send messages containing:
  - Payment confirmations > $100
  - Account credentials
  - Sensitive business information
  - Legal/contractual matters

### Content Validation
- Check for appropriate tone
- Verify no typos or errors
- Ensure message addresses the inquiry
- Confirm contact information is correct

## Success Path

On successful processing:
1. Create action plan in `/Plans/`
2. Create approval file in `/Pending_Approval/` (if reply needed)
3. Move original from `/Needs_Action/` to `/Done/`
4. Update Dashboard.md with processing record
5. Log activity to `/Logs/YYYY-MM-DD_whatsapp_processed.log`

## Error Handling

### Malformed Message File
- Log error details
- Move to `/Errors/` with error note
- Continue processing other files

### Missing Required Fields
- Attempt to process with available data
- Flag for manual review
- Log missing fields

### Unclear Intent
- Create action plan with "Review Required" flag
- Don't auto-draft reply
- Flag for human analysis

## Logging Details

### Success Log Entry
```
TIMESTAMP - SUCCESS - WhatsApp message processed
  From: Contact Name
  Priority: high
  Action: Reply drafted
  Plan Created: /Plans/WHATSAPP_PLAN_{id}.md
  Approval File: /Pending_Approval/WHATSAPP_ACTION_{id}.md
```

### Error Log Entry
```
TIMESTAMP - ERROR - WhatsApp processing failed
  From: Contact Name
  Error: error_message
  File: /Needs_Action/WHATSAPP_{id}.md
```

## Dashboard Updates

Add entry to Dashboard.md:
- Timestamp of processing
- Contact name
- Message summary (truncated)
- Priority level
- Actions taken
- Status (Pending Approval/Completed)
