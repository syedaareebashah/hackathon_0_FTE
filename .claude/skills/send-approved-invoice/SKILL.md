# Skill: send-approved-invoice

## Metadata
- **Name**: send-approved-invoice
- **Type**: Invoice Posting
- **Trigger**: Files in /Approved with type: invoice_post
- **MCP Server**: odoo-mcp
- **Approval Required**: Already approved (file in /Approved)

## Description

Use this skill to post/confirm draft invoices in Odoo after approval. This skill monitors the /Approved folder for invoice posting approvals and executes them via the Odoo MCP server.

## When to Use

- File appears in /Approved with type: invoice_post
- Manual request to post approved invoice
- Scheduled batch processing of approved invoices

## Workflow

### Step 1: Detect Approval File
Monitor /Approved folder for files matching pattern:
- `INVOICE_POST_*.md`
- Frontmatter contains `type: invoice_post`

### Step 2: Read Invoice Details
Extract from approval file:
- **invoice_id**: Odoo invoice ID to post
- **partner_name**: Customer name (for logging)
- **amount**: Invoice amount (for logging)
- **product_name**: Product/service (for logging)

### Step 3: Post Invoice in Odoo
Use the `post_invoice` MCP tool:
```
post_invoice(invoice_id=12345)
```

### Step 4: Handle Result

**Success:**
- Log to `/Logs/{date}_odoo_invoices.log`
- Move approval file to `/Done`
- Update `/Accounting/Current_Month.md` with posted invoice
- Update `/Dashboard.md`

**Failure:**
- Log error to `/Logs/{date}_odoo_invoices.log`
- Move approval file to `/Rejected` with error details
- Create alert in `/Needs_Action`

### Step 5: Update Accounting Records
Append to `/Accounting/Current_Month.md`:

```markdown
## {date} - Invoice Posted
- **Customer**: {partner_name}
- **Amount**: ${amount}
- **Product**: {product_name}
- **Odoo Invoice ID**: {invoice_id}
- **Invoice Number**: {invoice_name}
- **Status**: Posted/Confirmed
- **Revenue Recognized**: ${amount}
```

### Step 6: Update Dashboard
Add to `/Dashboard.md` under Recent Activity:
```markdown
- {timestamp}: Posted invoice {invoice_name} for {partner_name} (${amount})
```

## Error Handling

**Odoo connection failed:**
- Log error with full details
- Move approval to /Rejected
- Create manual task in /Needs_Action
- Notify in Dashboard

**Invoice not found:**
- Log error
- Move approval to /Rejected
- Alert user that invoice may have been deleted

**Invoice already posted:**
- Log warning
- Move approval to /Done (idempotent)
- Update accounting records

**Permission denied:**
- Log error
- Move approval to /Rejected
- Alert user about Odoo permissions

## Integration with Other Skills

**odoo-draft-invoice:**
- Creates draft invoice
- Creates approval file
- This skill posts after approval

**generate-ceo-briefing:**
- Reads posted invoices from Odoo
- Reports revenue from posted invoices
- Shows pending approvals

**process-needs-action:**
- May trigger invoice creation
- Monitors for invoice-related tasks

## Example Usage

**Approval file created:**
```markdown
---
type: invoice_post
invoice_id: 12345
partner_name: ABC Corp
amount: 2500.00
product_name: Consulting Services
created: 2026-02-18T10:00:00
---

# Invoice Posting Approval Required
...
```

**User moves to /Approved**

**Skill execution:**
1. Detect INVOICE_POST_12345_*.md in /Approved
2. Read invoice_id: 12345
3. Call post_invoice(12345) via MCP
4. Receive success: invoice_name="INV/2026/0042"
5. Log: "Posted invoice INV/2026/0042 for ABC Corp ($2,500.00)"
6. Move approval file to /Done
7. Update Accounting/Current_Month.md
8. Update Dashboard

**Result:**
- Invoice posted in Odoo
- Revenue recognized in accounting
- Approval file archived
- Dashboard updated

## Testing

**Test 1: DRY_RUN mode**
```bash
DRY_RUN=true python -c "
from odoo_mcp import post_invoice
import asyncio
result = asyncio.run(post_invoice(12345))
print(result)
"
```

**Test 2: Full workflow**
1. Create draft invoice using odoo-draft-invoice skill
2. Verify approval file created in /Pending_Approval
3. Move approval file to /Approved
4. Run send-approved-invoice skill
5. Verify invoice posted in Odoo
6. Verify accounting records updated
7. Verify approval file moved to /Done

**Test 3: Error handling**
1. Create approval file with invalid invoice_id
2. Move to /Approved
3. Run skill
4. Verify error logged
5. Verify approval moved to /Rejected

## Configuration

Ensure Odoo MCP server is configured in Claude config:
```json
{
  "mcpServers": {
    "odoo": {
      "command": "python",
      "args": ["mcp/odoo-mcp/odoo_mcp.py"],
      "env": {
        "ODOO_URL": "http://localhost:8069",
        "ODOO_DB": "ai_employee_db",
        "ODOO_USERNAME": "admin",
        "ODOO_PASSWORD": "admin123",
        "DRY_RUN": "false"
      }
    }
  }
}
```

## Security Notes

- Only processes files in /Approved (requires manual approval)
- All actions logged for audit trail
- Accounting records updated for transparency
- Errors move to /Rejected (not silently failed)
- Never logs Odoo password

## Automation

Can be triggered by:
- File watcher monitoring /Approved folder
- Scheduled cron job (e.g., every 15 minutes)
- Manual execution
- Ralph Wiggum loop for autonomous processing

**Example cron:**
```bash
*/15 * * * * cd /path/to/vault && python -c "from skills import send_approved_invoice; send_approved_invoice.process_all()"
```

---

**Status**: Production Ready
**Last Updated**: 2026-02-18
**Maintainer**: AI Employee System
