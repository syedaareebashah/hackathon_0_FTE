#!/usr/bin/env python3
"""
CEO Briefing Generator - Autonomous Version
Generates comprehensive Monday morning briefings with financial analysis,
task metrics, bottleneck detection, and proactive recommendations.

Can be run standalone or called by the generate-ceo-briefing skill.
"""

import os
import sys
import json
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict
import frontmatter
import xmlrpc.client

# Add vault root to path
VAULT_ROOT = Path(__file__).parent
sys.path.append(str(VAULT_ROOT))

from audit_logic import (
    analyze_transaction,
    detect_subscriptions,
    calculate_revenue,
    find_cost_leaks,
    parse_csv_transactions
)

# Directories
BRIEFINGS_DIR = VAULT_ROOT / "Briefings"
DONE_DIR = VAULT_ROOT / "Done"
PLANS_DIR = VAULT_ROOT / "Plans"
PENDING_APPROVAL_DIR = VAULT_ROOT / "Pending_Approval"
ACCOUNTING_DIR = VAULT_ROOT / "Accounting"
LOGS_DIR = VAULT_ROOT / "Logs"

# Ensure directories exist
BRIEFINGS_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)


def log_message(message):
    """Log to console and file"""
    timestamp = datetime.now()
    log_file = LOGS_DIR / f"{timestamp.strftime('%Y-%m-%d')}_ceo_briefing.log"
    log_entry = f"[{timestamp.isoformat()}] {message}\n"
    print(log_entry.strip())
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(log_entry)


def read_business_goals():
    """Read business goals from Business_Goals.md"""
    try:
        goals_file = VAULT_ROOT / "Business_Goals.md"
        if goals_file.exists():
            with open(goals_file, 'r', encoding='utf-8') as f:
                content = f.read()
                # Extract goals (simple parsing)
                goals = []
                for line in content.split('\n'):
                    if line.strip().startswith('- Goal') or line.strip().startswith('##'):
                        goals.append(line.strip())
                return goals if goals else ["No specific goals defined"]
        return ["Business_Goals.md not found"]
    except Exception as e:
        log_message(f"Error reading business goals: {e}")
        return ["Error reading goals"]


def scan_completed_tasks(days=7):
    """Scan Done folder for completed tasks in past N days"""
    try:
        cutoff_date = datetime.now() - timedelta(days=days)
        completed_tasks = []

        if not DONE_DIR.exists():
            return completed_tasks

        for filepath in DONE_DIR.glob("*.md"):
            try:
                mtime = datetime.fromtimestamp(filepath.stat().st_mtime)
                if mtime >= cutoff_date:
                    post = frontmatter.load(filepath)
                    completed_tasks.append({
                        'filename': filepath.name,
                        'type': post.get('type', 'unknown'),
                        'priority': post.get('priority', 'medium'),
                        'completed_date': mtime.isoformat(),
                        'content': post.content[:200]
                    })
            except Exception as e:
                log_message(f"Error processing {filepath.name}: {e}")
                continue

        return completed_tasks
    except Exception as e:
        log_message(f"Error scanning completed tasks: {e}")
        return []


def analyze_financial_data():
    """Analyze financial data from Accounting directory"""
    try:
        # Try CSV first
        csv_files = list(ACCOUNTING_DIR.glob("*.csv"))
        if csv_files:
            transactions = parse_csv_transactions(str(csv_files[0]))
            if transactions:
                revenue_data = calculate_revenue(transactions)
                subscriptions = detect_subscriptions(transactions)
                cost_leaks = find_cost_leaks(transactions, subscriptions)
                return {
                    'has_data': True,
                    'revenue': revenue_data,
                    'subscriptions': subscriptions,
                    'cost_leaks': cost_leaks,
                    'transactions': transactions
                }

        # Try Current_Month.md
        current_month = ACCOUNTING_DIR / "Current_Month.md"
        if current_month.exists():
            with open(current_month, 'r', encoding='utf-8') as f:
                content = f.read()
                if len(content.strip()) > 10:
                    # Parse simple format
                    transactions = []
                    for line in content.split('\n'):
                        if ':' in line and '$' in line:
                            # Simple parsing: date: description: $amount
                            parts = line.split(':')
                            if len(parts) >= 3:
                                try:
                                    amount_str = parts[-1].replace('$', '').strip()
                                    amount = float(amount_str)
                                    desc = ':'.join(parts[1:-1]).strip()
                                    txn = analyze_transaction(desc, amount)
                                    transactions.append(txn)
                                except:
                                    continue

                    if transactions:
                        revenue_data = calculate_revenue(transactions)
                        subscriptions = detect_subscriptions(transactions)
                        cost_leaks = find_cost_leaks(transactions, subscriptions)
                        return {
                            'has_data': True,
                            'revenue': revenue_data,
                            'subscriptions': subscriptions,
                            'cost_leaks': cost_leaks,
                            'transactions': transactions
                        }

        return {'has_data': False}
    except Exception as e:
        log_message(f"Error analyzing financial data: {e}")
        return {'has_data': False}


def fetch_odoo_data():
    """Fetch invoice and revenue data from Odoo"""
    try:
        odoo_url = os.getenv("ODOO_URL", "http://localhost:8069")
        odoo_db = os.getenv("ODOO_DB", "ai_employee_db")
        odoo_username = os.getenv("ODOO_USERNAME", "admin")
        odoo_password = os.getenv("ODOO_PASSWORD", "admin123")
        dry_run = os.getenv("DRY_RUN", "false").lower() == "true"

        if dry_run:
            log_message("[DRY_RUN] Skipping Odoo connection")
            return {
                'has_data': True,
                'draft_invoices': [
                    {'id': 12345, 'partner_name': 'Test Customer', 'amount_total': 1500.00}
                ],
                'posted_invoices': [
                    {'id': 12340, 'partner_name': 'ABC Corp', 'amount_total': 5000.00}
                ],
                'total_revenue': 5000.00,
                'pending_count': 1,
                'dry_run': True
            }

        # Connect to Odoo
        common = xmlrpc.client.ServerProxy(f'{odoo_url}/xmlrpc/2/common')
        uid = common.authenticate(odoo_db, odoo_username, odoo_password, {})

        if not uid:
            log_message("Odoo authentication failed")
            return {'has_data': False}

        models = xmlrpc.client.ServerProxy(f'{odoo_url}/xmlrpc/2/object')

        # Fetch draft invoices
        draft_ids = models.execute_kw(
            odoo_db, uid, odoo_password,
            'account.move', 'search',
            [[('move_type', '=', 'out_invoice'), ('state', '=', 'draft')]]
        )

        draft_invoices = []
        if draft_ids:
            drafts = models.execute_kw(
                odoo_db, uid, odoo_password,
                'account.move', 'read',
                [draft_ids],
                {'fields': ['id', 'partner_id', 'amount_total', 'name']}
            )
            for inv in drafts:
                draft_invoices.append({
                    'id': inv['id'],
                    'name': inv.get('name', 'Draft'),
                    'partner_name': inv['partner_id'][1] if inv.get('partner_id') else 'Unknown',
                    'amount_total': inv.get('amount_total', 0)
                })

        # Fetch posted invoices (this month)
        first_day = datetime.now().replace(day=1).strftime('%Y-%m-%d')
        posted_ids = models.execute_kw(
            odoo_db, uid, odoo_password,
            'account.move', 'search',
            [[('move_type', '=', 'out_invoice'), ('state', '=', 'posted'), ('invoice_date', '>=', first_day)]]
        )

        posted_invoices = []
        total_revenue = 0
        if posted_ids:
            posted = models.execute_kw(
                odoo_db, uid, odoo_password,
                'account.move', 'read',
                [posted_ids],
                {'fields': ['id', 'partner_id', 'amount_total', 'name', 'invoice_date']}
            )
            for inv in posted:
                amount = inv.get('amount_total', 0)
                posted_invoices.append({
                    'id': inv['id'],
                    'name': inv.get('name', ''),
                    'partner_name': inv['partner_id'][1] if inv.get('partner_id') else 'Unknown',
                    'amount_total': amount,
                    'invoice_date': inv.get('invoice_date', '')
                })
                total_revenue += amount

        log_message(f"Fetched Odoo data: {len(draft_invoices)} drafts, {len(posted_invoices)} posted, ${total_revenue:.2f} revenue")

        return {
            'has_data': True,
            'draft_invoices': draft_invoices,
            'posted_invoices': posted_invoices,
            'total_revenue': total_revenue,
            'pending_count': len(draft_invoices)
        }

    except Exception as e:
        log_message(f"Error fetching Odoo data: {e}")
        return {'has_data': False, 'error': str(e)}


def find_bottlenecks():
    """Find bottlenecks in Plans folder"""
    try:
        bottlenecks = []

        if not PLANS_DIR.exists():
            return bottlenecks

        for filepath in PLANS_DIR.glob("*.md"):
            try:
                post = frontmatter.load(filepath)
                status = post.get('status', 'unknown')
                created = post.get('created')

                if status == 'pending' and created:
                    try:
                        created_date = datetime.fromisoformat(created)
                        days_old = (datetime.now() - created_date).days

                        if days_old > 7:
                            bottlenecks.append({
                                'title': filepath.stem,
                                'days_delayed': days_old,
                                'severity': 'high' if days_old > 14 else 'medium',
                                'type': 'stale_plan'
                            })
                    except:
                        pass
            except Exception as e:
                continue

        return bottlenecks
    except Exception as e:
        log_message(f"Error finding bottlenecks: {e}")
        return []


def create_cost_optimization_approval(cost_leak):
    """Create approval file for cost optimization"""
    try:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"COST_OPTIMIZATION_{cost_leak['type']}_{timestamp}.md"
        filepath = PENDING_APPROVAL_DIR / filename

        content = f"""---
type: cost_optimization
action: {cost_leak['type']}
monthly_savings: {cost_leak.get('total_cost', 0)}
annual_savings: {cost_leak.get('total_cost', 0) * 12}
created: {datetime.now().isoformat()}
requires_approval: true
---

## Cost Optimization Recommendation

**Type:** {cost_leak['type']}
**Monthly Savings:** ${cost_leak.get('total_cost', 0):.2f}
**Annual Savings:** ${cost_leak.get('total_cost', 0) * 12:.2f}

### Details
{cost_leak.get('description', 'No description')}

### Items
{chr(10).join(f"- {item}" for item in cost_leak.get('items', []))}

### Recommendation
{cost_leak.get('recommendation', 'Review and optimize')}

### Action Required
Move this file to /Approved to proceed with optimization.
Move to /Rejected to keep current setup.
"""

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

        log_message(f"Created cost optimization approval: {filename}")
        return filename
    except Exception as e:
        log_message(f"Error creating approval file: {e}")
        return None


def generate_briefing():
    """Generate the CEO briefing"""
    log_message("Starting CEO briefing generation...")

    # Collect data
    log_message("Collecting data...")
    goals = read_business_goals()
    completed_tasks = scan_completed_tasks(7)
    financial_data = analyze_financial_data()
    odoo_data = fetch_odoo_data()
    bottlenecks = find_bottlenecks()

    # Generate briefing content
    today = datetime.now()
    briefing_date = today.strftime('%Y-%m-%d')
    briefing_file = BRIEFINGS_DIR / f"{briefing_date}_Monday_Briefing.md"

    log_message(f"Generating briefing: {briefing_file.name}")

    # Build briefing content
    content = f"""---
type: ceo_briefing
date: {briefing_date}
week_ending: {briefing_date}
generated: {today.isoformat()}
---

# Monday Morning CEO Briefing
**Week Ending:** {today.strftime('%B %d, %Y')}
**Generated:** {today.strftime('%B %d, %Y at %I:%M %p')}

---

## 📊 Executive Summary

"""

    # Add financial summary
    if financial_data['has_data']:
        revenue = financial_data['revenue']['total_revenue']
        content += f"**Overall Status:** {'🟢 Green' if revenue > 0 else '🟡 Yellow'}\n\n"
        content += f"This week, the business generated ${revenue:,.2f} in revenue with {len(completed_tasks)} completed tasks. "
    else:
        content += f"**Overall Status:** 🟡 Yellow (No financial data available)\n\n"
        content += f"This week, {len(completed_tasks)} tasks were completed. "

    content += f"{len(bottlenecks)} bottleneck(s) identified.\n\n"

    content += "**Key Highlights:**\n"
    if financial_data['has_data'] and financial_data['revenue']['total_revenue'] > 0:
        content += f"- ✅ Revenue: ${financial_data['revenue']['total_revenue']:,.2f}\n"
    content += f"- ✅ {len(completed_tasks)} tasks completed\n"
    if bottlenecks:
        content += f"- ⚠️ {len(bottlenecks)} bottleneck(s) requiring attention\n"
    if financial_data['has_data'] and financial_data['cost_leaks']:
        total_savings = sum(leak.get('total_cost', 0) for leak in financial_data['cost_leaks'])
        content += f"- 💡 ${total_savings:.2f}/month in potential cost savings identified\n"

    content += "\n---\n\n## 💰 Financial Performance\n\n"

    if financial_data['has_data']:
        rev = financial_data['revenue']
        content += f"""### Revenue
- **Total Revenue:** ${rev['total_revenue']:,.2f}
- **Transaction Count:** {rev['transaction_count']}
- **Average Transaction:** ${rev['avg_transaction']:,.2f}
- **Largest Deal:** ${rev['largest_transaction']:,.2f}

"""
    else:
        content += "**Status:** ⚠️ No financial data available\n\n"
        content += "**Recommendation:** Add bank CSV or populate /Accounting/Current_Month.md\n\n"

    # Add Odoo data
    if odoo_data['has_data']:
        content += f"""### Odoo Invoices (This Month)
- **Posted Invoices:** {len(odoo_data.get('posted_invoices', []))} invoices
- **Total Revenue:** ${odoo_data.get('total_revenue', 0):,.2f}
- **Draft Invoices:** {odoo_data.get('pending_count', 0)} pending approval
- **Open Payments:** ${sum(inv['amount_total'] for inv in odoo_data.get('draft_invoices', [])):,.2f}

"""
        if odoo_data.get('draft_invoices'):
            content += "**Draft Invoices Awaiting Approval:**\n"
            for inv in odoo_data['draft_invoices'][:5]:  # Show top 5
                content += f"- {inv.get('name', 'Draft')} - {inv['partner_name']}: ${inv['amount_total']:,.2f}\n"
            content += "\n"
    else:
        content += "### Odoo Invoices\n"
        content += "**Status:** ⚠️ Odoo connection unavailable\n\n"

    content += "---\n\n## ✅ Completed Tasks\n\n"
    content += f"**Total Completed:** {len(completed_tasks)} tasks\n\n"

    # Group by type
    by_type = defaultdict(list)
    for task in completed_tasks:
        by_type[task['type']].append(task)

    content += "### By Category\n"
    content += "| Category | Count | Priority Breakdown |\n"
    content += "|----------|-------|-------------------|\n"
    for task_type, tasks in by_type.items():
        high = sum(1 for t in tasks if t['priority'] == 'high')
        medium = sum(1 for t in tasks if t['priority'] == 'medium')
        low = sum(1 for t in tasks if t['priority'] == 'low')
        content += f"| {task_type} | {len(tasks)} | High: {high}, Medium: {medium}, Low: {low} |\n"

    content += "\n---\n\n## 🚧 Bottlenecks & Blockers\n\n"

    if bottlenecks:
        content += "| Issue | Severity | Days Delayed | Type |\n"
        content += "|-------|----------|--------------|------|\n"
        for bottleneck in bottlenecks:
            content += f"| {bottleneck['title']} | {bottleneck['severity']} | {bottleneck['days_delayed']} days | {bottleneck['type']} |\n"
    else:
        content += "**No bottlenecks detected** ✅\n"

    content += "\n---\n\n## 💸 Cost Leaks & Optimization Opportunities\n\n"

    if financial_data['has_data'] and financial_data['cost_leaks']:
        total_savings = sum(leak.get('total_cost', 0) for leak in financial_data['cost_leaks'])
        content += f"**Total Potential Savings:** ${total_savings:.2f}/month (${total_savings * 12:.2f}/year)\n\n"

        content += "### Detected Issues\n\n"
        for leak in financial_data['cost_leaks']:
            content += f"**{leak['type'].replace('_', ' ').title()}**\n"
            content += f"- {leak['description']}\n"
            content += f"- Potential savings: ${leak.get('total_cost', 0):.2f}/month\n"
            content += f"- Recommendation: {leak['recommendation']}\n\n"

            # Create approval file
            create_cost_optimization_approval(leak)
    else:
        content += "**Status:** No cost leak analysis available (requires financial data)\n\n"

    content += "---\n\n## 💡 Proactive Suggestions\n\n"
    content += "### Immediate Actions (This Week)\n\n"

    suggestion_count = 1
    if not financial_data['has_data']:
        content += f"{suggestion_count}. **Set Up Financial Data Integration**\n"
        content += "   - Export bank transactions to CSV\n"
        content += "   - Place in /Accounting/ folder\n"
        content += "   - Enable full financial analysis\n\n"
        suggestion_count += 1

    if bottlenecks:
        content += f"{suggestion_count}. **Address Bottlenecks**\n"
        content += f"   - {len(bottlenecks)} stale plan(s) need attention\n"
        content += "   - Review /Plans folder\n"
        content += "   - Close or escalate delayed items\n\n"
        suggestion_count += 1

    if financial_data['has_data'] and financial_data['cost_leaks']:
        content += f"{suggestion_count}. **Approve Cost Optimizations**\n"
        content += f"   - Review {len(financial_data['cost_leaks'])} optimization(s) in /Pending_Approval\n"
        content += f"   - Potential savings: ${sum(l.get('total_cost', 0) for l in financial_data['cost_leaks']):.2f}/month\n\n"

    content += "---\n\n## 📈 Progress Toward Business Goals\n\n"
    for goal in goals[:3]:  # Show first 3 goals
        content += f"### {goal}\n"
        content += "- **Status:** In Progress\n"
        content += f"- **This Week:** {len([t for t in completed_tasks if t['priority'] == 'high'])} high-priority tasks completed\n\n"

    content += "---\n\n## 🎯 Recommended Focus for This Week\n\n"
    content += "Based on the analysis above:\n\n"
    content += "1. **Priority 1** - "
    if not financial_data['has_data']:
        content += "Set up financial data integration\n"
    elif bottlenecks:
        content += f"Address {len(bottlenecks)} bottleneck(s)\n"
    else:
        content += "Continue current momentum\n"

    content += "2. **Priority 2** - "
    if financial_data['has_data'] and financial_data['cost_leaks']:
        content += f"Review cost optimizations (${sum(l.get('total_cost', 0) for l in financial_data['cost_leaks']):.2f}/month savings)\n"
    else:
        content += "Maintain task completion velocity\n"

    content += "3. **Priority 3** - "
    content += "Plan next week's objectives\n"

    content += "\n---\n\n*Generated by AI Employee Vault - Autonomous CEO Briefing System*\n"
    content += f"*Next briefing scheduled for: {(today + timedelta(days=7)).strftime('%B %d, %Y')}*\n"

    # Write briefing
    with open(briefing_file, 'w', encoding='utf-8') as f:
        f.write(content)

    log_message(f"[OK] Briefing generated: {briefing_file.name}")
    log_message(f"[OK] {len(completed_tasks)} tasks analyzed")
    log_message(f"[OK] {len(bottlenecks)} bottlenecks identified")
    if financial_data['has_data']:
        log_message(f"[OK] Financial data analyzed: ${financial_data['revenue']['total_revenue']:,.2f} revenue")
        if financial_data['cost_leaks']:
            log_message(f"[OK] {len(financial_data['cost_leaks'])} cost optimization(s) created")

    return str(briefing_file)


if __name__ == "__main__":
    try:
        briefing_path = generate_briefing()
        print(f"\n✅ CEO Briefing generated successfully!")
        print(f"📄 Location: {briefing_path}")
        print(f"\nOpen the file to review your weekly business intelligence report.")
    except Exception as e:
        print(f"\n❌ Error generating briefing: {e}")
        sys.exit(1)
