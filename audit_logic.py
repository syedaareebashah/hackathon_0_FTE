#!/usr/bin/env python3
"""
Audit Logic Helper for CEO Briefing
Analyzes transactions, detects subscriptions, finds cost leaks, and calculates metrics.
"""

import re
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
from collections import defaultdict

# Subscription patterns (case-insensitive)
SUBSCRIPTION_PATTERNS = {
    'streaming': [
        'netflix', 'spotify', 'apple music', 'youtube premium', 'hulu',
        'disney+', 'amazon prime', 'hbo max', 'paramount+', 'peacock'
    ],
    'software': [
        'adobe', 'microsoft 365', 'office 365', 'github', 'dropbox',
        'google workspace', 'slack', 'zoom', 'notion', 'figma', 'canva'
    ],
    'cloud': [
        'aws', 'azure', 'google cloud', 'digitalocean', 'heroku',
        'vercel', 'netlify', 'cloudflare'
    ],
    'saas': [
        'salesforce', 'hubspot', 'mailchimp', 'sendgrid', 'twilio',
        'stripe', 'paypal', 'quickbooks', 'freshbooks'
    ],
    'utilities': [
        'domain', 'hosting', 'ssl', 'vpn', 'antivirus', 'backup'
    ]
}

# Cost leak indicators
COST_LEAK_INDICATORS = {
    'duplicate': ['multiple subscriptions to similar services'],
    'unused': ['no activity in 30+ days', 'trial period ended'],
    'overpriced': ['cheaper alternatives available'],
    'unnecessary': ['feature overlap with existing tools']
}


def analyze_transaction(description: str, amount: float, date: str = None) -> Dict:
    """
    Analyze a single transaction and categorize it.

    Args:
        description: Transaction description
        amount: Transaction amount (positive for income, negative for expense)
        date: Transaction date (ISO format)

    Returns:
        Dict with category, type, flags, and metadata
    """
    desc_lower = description.lower()

    result = {
        'description': description,
        'amount': amount,
        'date': date,
        'type': 'income' if amount > 0 else 'expense',
        'category': 'uncategorized',
        'subcategory': None,
        'is_subscription': False,
        'is_recurring': False,
        'flags': []
    }

    # Categorize by subscription patterns
    for category, patterns in SUBSCRIPTION_PATTERNS.items():
        for pattern in patterns:
            if pattern in desc_lower:
                result['category'] = 'subscription'
                result['subcategory'] = category
                result['is_subscription'] = True
                break
        if result['is_subscription']:
            break

    # Check for other expense categories
    if not result['is_subscription'] and amount < 0:
        if any(word in desc_lower for word in ['salary', 'payroll', 'wage']):
            result['category'] = 'payroll'
        elif any(word in desc_lower for word in ['rent', 'lease', 'office']):
            result['category'] = 'rent'
        elif any(word in desc_lower for word in ['tax', 'vat', 'gst']):
            result['category'] = 'tax'
        elif any(word in desc_lower for word in ['marketing', 'ads', 'advertising']):
            result['category'] = 'marketing'
        elif any(word in desc_lower for word in ['travel', 'flight', 'hotel']):
            result['category'] = 'travel'
        elif any(word in desc_lower for word in ['equipment', 'hardware', 'laptop']):
            result['category'] = 'equipment'

    # Check for income categories
    if amount > 0:
        if any(word in desc_lower for word in ['invoice', 'payment received', 'client']):
            result['category'] = 'revenue'
            result['subcategory'] = 'client_payment'
        elif any(word in desc_lower for word in ['refund', 'reimbursement']):
            result['category'] = 'refund'

    # Flag potential issues
    if result['is_subscription'] and abs(amount) > 100:
        result['flags'].append('high_cost_subscription')

    if any(word in desc_lower for word in ['trial', 'free trial']):
        result['flags'].append('trial_subscription')

    return result


def detect_subscriptions(transactions: List[Dict]) -> List[Dict]:
    """
    Detect recurring subscriptions from transaction list.

    Args:
        transactions: List of transaction dicts

    Returns:
        List of detected subscriptions with metadata
    """
    # Group transactions by similar descriptions
    grouped = defaultdict(list)

    for txn in transactions:
        if txn.get('is_subscription'):
            # Normalize description for grouping
            desc_normalized = re.sub(r'\d+', '', txn['description'].lower())
            desc_normalized = re.sub(r'[^\w\s]', '', desc_normalized).strip()
            grouped[desc_normalized].append(txn)

    subscriptions = []

    for desc, txns in grouped.items():
        if len(txns) >= 2:  # Recurring if appears 2+ times
            subscription = {
                'name': txns[0]['description'],
                'category': txns[0]['subcategory'],
                'frequency': len(txns),
                'avg_amount': sum(t['amount'] for t in txns) / len(txns),
                'total_spent': sum(t['amount'] for t in txns),
                'last_charge': max(t.get('date', '') for t in txns if t.get('date')),
                'is_recurring': True,
                'transactions': txns
            }
            subscriptions.append(subscription)

    return subscriptions


def calculate_revenue(transactions: List[Dict]) -> Dict:
    """
    Calculate revenue metrics from transactions.

    Args:
        transactions: List of transaction dicts

    Returns:
        Dict with revenue metrics
    """
    revenue_txns = [t for t in transactions if t['amount'] > 0 and t.get('category') == 'revenue']

    total_revenue = sum(t['amount'] for t in revenue_txns)
    avg_transaction = total_revenue / len(revenue_txns) if revenue_txns else 0

    return {
        'total_revenue': total_revenue,
        'transaction_count': len(revenue_txns),
        'avg_transaction': avg_transaction,
        'largest_transaction': max((t['amount'] for t in revenue_txns), default=0),
        'smallest_transaction': min((t['amount'] for t in revenue_txns), default=0),
        'revenue_transactions': revenue_txns
    }


def find_cost_leaks(transactions: List[Dict], subscriptions: List[Dict]) -> List[Dict]:
    """
    Identify potential cost leaks and optimization opportunities.

    Args:
        transactions: List of all transactions
        subscriptions: List of detected subscriptions

    Returns:
        List of cost leak findings with recommendations
    """
    leaks = []

    # Check for duplicate subscriptions in same category
    category_counts = defaultdict(list)
    for sub in subscriptions:
        category_counts[sub['category']].append(sub)

    for category, subs in category_counts.items():
        if len(subs) > 1:
            leaks.append({
                'type': 'duplicate_subscriptions',
                'category': category,
                'severity': 'medium',
                'description': f"Multiple {category} subscriptions detected",
                'items': [s['name'] for s in subs],
                'total_cost': sum(s['total_spent'] for s in subs),
                'recommendation': f"Consider consolidating {category} subscriptions to reduce costs"
            })

    # Check for high-cost subscriptions
    for sub in subscriptions:
        if abs(sub['avg_amount']) > 100:
            leaks.append({
                'type': 'high_cost_subscription',
                'category': sub['category'],
                'severity': 'low',
                'description': f"High-cost subscription: {sub['name']}",
                'items': [sub['name']],
                'total_cost': abs(sub['total_spent']),
                'recommendation': f"Review if {sub['name']} is providing sufficient value for ${abs(sub['avg_amount']):.2f}/month"
            })

    # Check for trial subscriptions that may have converted
    trial_subs = [t for t in transactions if 'trial_subscription' in t.get('flags', [])]
    if trial_subs:
        leaks.append({
            'type': 'trial_conversions',
            'category': 'subscription',
            'severity': 'medium',
            'description': f"{len(trial_subs)} trial subscriptions detected",
            'items': [t['description'] for t in trial_subs],
            'total_cost': sum(abs(t['amount']) for t in trial_subs),
            'recommendation': "Review trial subscriptions - cancel if not needed before billing"
        })

    return leaks


def analyze_spending_trends(transactions: List[Dict], days: int = 30) -> Dict:
    """
    Analyze spending trends over time period.

    Args:
        transactions: List of transaction dicts
        days: Number of days to analyze

    Returns:
        Dict with spending trend analysis
    """
    expenses = [t for t in transactions if t['amount'] < 0]

    # Group by category
    by_category = defaultdict(float)
    for txn in expenses:
        by_category[txn['category']] += abs(txn['amount'])

    total_expenses = sum(abs(t['amount']) for t in expenses)

    return {
        'total_expenses': total_expenses,
        'expense_count': len(expenses),
        'avg_expense': total_expenses / len(expenses) if expenses else 0,
        'by_category': dict(by_category),
        'top_categories': sorted(by_category.items(), key=lambda x: x[1], reverse=True)[:5]
    }


def parse_csv_transactions(csv_path: str) -> List[Dict]:
    """
    Parse bank CSV file and convert to transaction dicts.

    Args:
        csv_path: Path to CSV file

    Returns:
        List of transaction dicts
    """
    import csv

    transactions = []

    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)

            for row in reader:
                # Try to detect common CSV formats
                description = row.get('Description') or row.get('description') or row.get('Memo') or ''
                amount_str = row.get('Amount') or row.get('amount') or '0'
                date = row.get('Date') or row.get('date') or ''

                # Clean amount (remove currency symbols, commas)
                amount_str = re.sub(r'[^\d.-]', '', amount_str)
                amount = float(amount_str) if amount_str else 0

                txn = analyze_transaction(description, amount, date)
                transactions.append(txn)

    except Exception as e:
        print(f"Error parsing CSV: {e}")

    return transactions


if __name__ == "__main__":
    # Test the functions
    test_transactions = [
        {'description': 'Netflix Subscription', 'amount': -15.99, 'date': '2026-02-01'},
        {'description': 'Spotify Premium', 'amount': -9.99, 'date': '2026-02-01'},
        {'description': 'Client Payment - Invoice #123', 'amount': 5000, 'date': '2026-02-05'},
        {'description': 'Adobe Creative Cloud', 'amount': -52.99, 'date': '2026-02-10'},
        {'description': 'AWS Services', 'amount': -150.00, 'date': '2026-02-12'},
    ]

    analyzed = [analyze_transaction(t['description'], t['amount'], t['date']) for t in test_transactions]

    print("Analyzed Transactions:")
    for txn in analyzed:
        print(f"  {txn['description']}: ${txn['amount']} - {txn['category']}/{txn['subcategory']}")

    subscriptions = detect_subscriptions(analyzed)
    print(f"\nDetected {len(subscriptions)} subscriptions")

    revenue = calculate_revenue(analyzed)
    print(f"\nRevenue: ${revenue['total_revenue']}")

    leaks = find_cost_leaks(analyzed, subscriptions)
    print(f"\nFound {len(leaks)} potential cost leaks")
