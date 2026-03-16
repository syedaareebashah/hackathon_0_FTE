---
name: process-needs-action
description: Core skill - Use whenever files appear in /Needs_Action (from watchers or manual). Read file, create Plan.md in /Plans with checkboxes, suggest actions per Handbook, create Pending_Approval if sensitive, move file to /Done when planned.
---

# Process Needs Action Skill

## Purpose
This skill handles files that appear in the /Needs_Action folder, either from automated watchers or manual placement.

## Steps
1. Read the file content from /Needs_Action
2. Create a Plan.md in /Plans with actionable checkboxes
3. Suggest appropriate actions based on Company Handbook rules
4. If sensitive (payment > $100 or new recipient), create Pending_Approval item
5. Move processed file to /Done folder
6. Always log the action taken

## Examples
- Email processing: Create response plan, flag if sensitive
- File processing: Extract information, create action items
- WhatsApp message: Parse request, suggest response, log

## Handoff Conditions
- Payment requests > $100 → Pending_Approval
- New vendors/recipients → Pending_Approval
- Urgent keywords (urgent, asap, invoice, payment) → Priority processing