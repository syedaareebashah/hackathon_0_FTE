# Odoo Integration - Test Instructions

## Prerequisites

1. **Odoo Community Edition** running on http://localhost:8069
2. **Database**: ai_employee_db
3. **Credentials**: admin / admin123
4. **Python packages**: `pip install mcp`

## Test 1: MCP Server Startup (DRY_RUN)

**Objective**: Verify MCP server starts and authenticates

**Steps:**
```bash
cd mcp/odoo-mcp
DRY_RUN=true python odoo_mcp.py
```

**Expected Output:**
```
[INFO] Starting Odoo MCP Server
[INFO] Odoo URL: http://localhost:8069
[INFO] Database: ai_employee_db
[INFO] DRY_RUN: True
[INFO] [DRY_RUN] Skipping Odoo connection
```

**Success Criteria:**
- Server starts without errors
- DRY_RUN mode acknowledged
- No actual Odoo connection attempted

---

## Test 2: Create Draft Invoice (DRY_RUN)

**Objective**: Test draft invoice creation in dry-run mode

**Steps:**
```bash
# Set environment
export DRY_RUN=true
export ODOO_URL=http://localhost:8069
export ODOO_DB=ai_employee_db
export ODOO_USERNAME=admin
export ODOO_PASSWORD=admin123

# Test via Python
python -c "
import asyncio
import sys
sys.path.append('mcp/odoo-mcp')
from odoo_mcp import create_draft_invoice

result = asyncio.run(create_draft_invoice(
    partner_name='Test Customer',
    amount=1500.00,
    product_name='Consulting Services',
    due_date='2026-03-20'
))
print(result)
"
```

**Expected Output:**
```json
{
  "success": true,
  "invoice_id": 12345,
  "partner_name": "Test Customer",
  "amount": 1500.0,
  "product_name": "Consulting Services",
  "due_date": "2026-03-20",
  "state": "draft",
  "dry_run": true
}
```

**Success Criteria:**
- Returns fake invoice_id
- All fields populated correctly
- dry_run flag set to true

---

## Test 3: Search Draft Invoices (DRY_RUN)

**Objective**: Test searching for draft invoices

**Steps:**
```bash
python -c "
import asyncio
import sys
sys.path.append('mcp/odoo-mcp')
from odoo_mcp import search_draft_invoices

result = asyncio.run(search_draft_invoices())
print(result)
"
```

**Expected Output:**
```json
{
  "success": true,
  "count": 2,
  "invoices": [
    {
      "id": 12345,
      "partner_name": "Test Customer 1",
      "amount_total": 1500.0,
      "invoice_date": "2026-02-18",
      "state": "draft"
    },
    ...
  ],
  "dry_run": true
}
```

**Success Criteria:**
- Returns list of fake invoices
- Count matches invoice list length
- dry_run flag present

---

## Test 4: Post Invoice (DRY_RUN)

**Objective**: Test posting/confirming invoice

**Steps:**
```bash
python -c "
import asyncio
import sys
sys.path.append('mcp/odoo-mcp')
from odoo_mcp import post_invoice

result = asyncio.run(post_invoice(invoice_id=12345))
print(result)
"
```

**Expected Output:**
```json
{
  "success": true,
  "invoice_id": 12345,
  "state": "posted",
  "dry_run": true
}
```

**Success Criteria:**
- Returns success
- State changed to "posted"
- dry_run flag present

---

## Test 5: CEO Briefing with Odoo Data (DRY_RUN)

**Objective**: Verify CEO briefing includes Odoo data

**Steps:**
```bash
DRY_RUN=true python generate_briefing.py
```

**Expected Output:**
- Briefing file created in /Briefings
- Contains "Odoo Invoices (This Month)" section
- Shows draft and posted invoice counts
- Shows total revenue from Odoo

**Success Criteria:**
- Briefing generated successfully
- Odoo section present with dry-run data
- No errors in log

---

## Test 6: Full Workflow - Draft Invoice Creation

**Objective**: Test complete invoice creation workflow

**Steps:**

1. **Create test email in Needs_Action:**
```bash
cat > Needs_Action/EMAIL_invoice_request.md << 'EOF'
---
type: email
from: client@example.com
subject: Invoice Request
---

Please create an invoice for ABC Corp for $2,500 for consulting services rendered in February. Due in 30 days.
EOF
```

2. **Manually trigger odoo-draft-invoice skill:**
   - Read the email
   - Extract: partner_name="ABC Corp", amount=2500, product_name="Consulting Services February"
   - Calculate due_date (today + 30 days)
   - Call create_draft_invoice MCP tool
   - Create approval file in /Pending_Approval

3. **Verify results:**
```bash
# Check approval file created
ls -la Pending_Approval/INVOICE_POST_*

# Check accounting updated
cat Accounting/Current_Month.md | grep "ABC Corp"

# Check dashboard updated
cat Dashboard.md | grep "draft invoice"

# Check logs
tail Logs/$(date +%Y-%m-%d)_odoo_invoices.log
```

**Success Criteria:**
- Approval file created with correct details
- Accounting/Current_Month.md updated
- Dashboard shows activity
- Logs show invoice creation

---

## Test 7: Full Workflow - Invoice Posting

**Objective**: Test complete invoice posting workflow

**Steps:**

1. **Move approval to /Approved:**
```bash
mv Pending_Approval/INVOICE_POST_12345_*.md Approved/
```

2. **Manually trigger send-approved-invoice skill:**
   - Detect approval file in /Approved
   - Read invoice_id
   - Call post_invoice MCP tool
   - Handle result

3. **Verify results:**
```bash
# Check approval moved to Done
ls -la Done/INVOICE_POST_*

# Check accounting updated with posted status
cat Accounting/Current_Month.md | grep "Posted"

# Check dashboard
cat Dashboard.md | grep "Posted invoice"

# Check logs
tail Logs/$(date +%Y-%m-%d)_odoo_invoices.log
```

**Success Criteria:**
- Approval file moved to /Done
- Accounting shows "Posted/Confirmed" status
- Dashboard shows posting activity
- Logs show successful posting

---

## Test 8: Real Odoo Connection (Optional)

**Objective**: Test with actual Odoo instance

**Prerequisites:**
- Odoo running on localhost:8069
- Database ai_employee_db created
- Admin user configured

**Steps:**

1. **Start Odoo:**
```bash
# Follow Odoo installation instructions
# Ensure database ai_employee_db exists
```

2. **Test authentication:**
```bash
unset DRY_RUN
python -c "
import xmlrpc.client
common = xmlrpc.client.ServerProxy('http://localhost:8069/xmlrpc/2/common')
uid = common.authenticate('ai_employee_db', 'admin', 'admin123', {})
print(f'Authenticated as user ID: {uid}')
"
```

3. **Create real draft invoice:**
```bash
python -c "
import asyncio
import sys
sys.path.append('mcp/odoo-mcp')
from odoo_mcp import create_draft_invoice

result = asyncio.run(create_draft_invoice(
    partner_name='Real Customer',
    amount=1000.00,
    product_name='Test Service',
    due_date='2026-03-20'
))
print(result)
"
```

4. **Verify in Odoo UI:**
   - Login to http://localhost:8069
   - Navigate to Invoicing > Customers > Invoices
   - Verify draft invoice appears

**Success Criteria:**
- Authentication successful
- Invoice created in Odoo
- Visible in Odoo UI
- Correct customer, amount, product

---

## Test 9: Error Handling

**Objective**: Test error scenarios

**Test 9a: Invalid Odoo credentials**
```bash
export ODOO_PASSWORD=wrong_password
python -c "
import asyncio
import sys
sys.path.append('mcp/odoo-mcp')
from odoo_mcp import create_draft_invoice

result = asyncio.run(create_draft_invoice(
    partner_name='Test',
    amount=100,
    product_name='Test',
    due_date='2026-03-01'
))
print(result)
"
```

**Expected**: Error logged, returns success=false

**Test 9b: Odoo server unreachable**
```bash
export ODOO_URL=http://localhost:9999
# (wrong port)
```

**Expected**: Connection error, graceful fallback in DRY_RUN

**Test 9c: Invalid invoice ID for posting**
```bash
python -c "
import asyncio
import sys
sys.path.append('mcp/odoo-mcp')
from odoo_mcp import post_invoice

result = asyncio.run(post_invoice(invoice_id=99999))
print(result)
"
```

**Expected**: Error returned, invoice not found

---

## Test 10: Integration Test - Ralph Wiggum Loop

**Objective**: Test autonomous invoice processing

**Steps:**

1. **Create multiple invoice requests:**
```bash
for i in {1..3}; do
  cat > Needs_Action/EMAIL_invoice_$i.md << EOF
---
type: email
from: client$i@example.com
---
Please invoice Customer $i for \$${i}000 for services.
EOF
done
```

2. **Run Ralph loop:**
```bash
python ralph_loop.py "Process all invoice requests in Needs_Action using odoo-draft-invoice skill" \
  --completion-promise "INVOICES_PROCESSED" \
  --max-iterations 5
```

3. **Verify:**
   - All emails processed
   - Draft invoices created
   - Approval files in /Pending_Approval
   - Accounting updated

**Success Criteria:**
- Loop completes successfully
- All invoices created
- No errors in logs

---

## Troubleshooting

### Issue: "MCP SDK not installed"
**Solution:**
```bash
pip install mcp
```

### Issue: "Odoo authentication failed"
**Solution:**
- Verify Odoo is running: `curl http://localhost:8069`
- Check credentials in environment variables
- Verify database exists in Odoo

### Issue: "Module xmlrpc.client not found"
**Solution:**
- xmlrpc.client is built-in to Python 3
- Ensure using Python 3.7+

### Issue: "Permission denied in Odoo"
**Solution:**
- Verify admin user has Invoicing permissions
- Check Odoo user access rights

### Issue: "Invoice not created"
**Solution:**
- Check odoo_mcp.log for errors
- Verify partner/product creation succeeded
- Check Odoo UI for validation errors

---

## Performance Benchmarks

**Expected Performance:**
- Draft invoice creation: <2 seconds
- Search draft invoices: <1 second
- Post invoice: <2 seconds
- CEO briefing with Odoo data: <5 seconds

**Resource Usage:**
- Memory: <100MB
- CPU: Low (mostly I/O bound)
- Network: Minimal (local Odoo connection)

---

## Security Checklist

- [ ] Odoo credentials stored in environment variables (not hardcoded)
- [ ] DRY_RUN mode available for testing
- [ ] All actions logged for audit trail
- [ ] Approval required before posting invoices
- [ ] Passwords never logged
- [ ] Error messages don't expose sensitive data

---

**Test Status**: Ready for execution
**Last Updated**: 2026-02-18
**Estimated Test Time**: 30-45 minutes (all tests)
