#!/usr/bin/env python3
"""
Odoo Community MCP Server
Provides JSON-RPC integration with Odoo for invoice management.
"""

import os
import sys
import json
import logging
from datetime import datetime
import xmlrpc.client
from typing import Any, Dict, List, Optional

# Add MCP SDK to path if needed
try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent
except ImportError:
    print("Error: MCP SDK not installed. Install with: pip install mcp", file=sys.stderr)
    sys.exit(1)

# Configuration
ODOO_URL = os.getenv("ODOO_URL", "http://localhost:8069")
ODOO_DB = os.getenv("ODOO_DB", "ai_employee_db")
ODOO_USERNAME = os.getenv("ODOO_USERNAME", "admin")
ODOO_PASSWORD = os.getenv("ODOO_PASSWORD", "admin123")
DRY_RUN = os.getenv("DRY_RUN", "false").lower() == "true"

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler('odoo_mcp.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Global Odoo connection
odoo_uid = None
odoo_models = None
odoo_common = None


def authenticate_odoo():
    """Authenticate with Odoo and return uid"""
    global odoo_uid, odoo_models, odoo_common

    try:
        logger.info(f"Authenticating with Odoo at {ODOO_URL}")

        # Connect to common endpoint
        odoo_common = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/common')

        # Authenticate
        odoo_uid = odoo_common.authenticate(ODOO_DB, ODOO_USERNAME, ODOO_PASSWORD, {})

        if not odoo_uid:
            raise Exception("Authentication failed - invalid credentials")

        # Connect to object endpoint
        odoo_models = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/object')

        logger.info(f"Successfully authenticated as user ID: {odoo_uid}")
        return True

    except Exception as e:
        logger.error(f"Odoo authentication failed: {e}")
        if DRY_RUN:
            logger.warning("DRY_RUN mode: continuing without real connection")
            odoo_uid = 1  # Fake uid for dry-run
            return True
        return False


def execute_odoo(model: str, method: str, *args, **kwargs):
    """Execute Odoo method via XML-RPC"""
    if DRY_RUN:
        logger.info(f"[DRY_RUN] Would execute: {model}.{method}({args}, {kwargs})")
        return {"dry_run": True, "model": model, "method": method}

    try:
        result = odoo_models.execute_kw(
            ODOO_DB, odoo_uid, ODOO_PASSWORD,
            model, method, args, kwargs
        )
        return result
    except Exception as e:
        logger.error(f"Odoo execution error: {e}")
        raise


async def create_draft_invoice(
    partner_name: str,
    amount: float,
    product_name: str,
    due_date: str
) -> Dict[str, Any]:
    """
    Create a draft invoice in Odoo.

    Args:
        partner_name: Customer/partner name
        amount: Invoice amount
        product_name: Product/service description
        due_date: Due date (YYYY-MM-DD format)

    Returns:
        Dict with invoice_id and status
    """
    try:
        logger.info(f"Creating draft invoice for {partner_name}, amount: {amount}")

        if DRY_RUN:
            fake_invoice_id = 12345
            logger.info(f"[DRY_RUN] Created draft invoice ID: {fake_invoice_id}")
            return {
                "success": True,
                "invoice_id": fake_invoice_id,
                "partner_name": partner_name,
                "amount": amount,
                "product_name": product_name,
                "due_date": due_date,
                "state": "draft",
                "dry_run": True
            }

        # Step 1: Find or create partner
        partner_ids = execute_odoo(
            'res.partner', 'search',
            [[('name', '=', partner_name)]],
            {'limit': 1}
        )

        if partner_ids:
            partner_id = partner_ids[0]
            logger.info(f"Found existing partner ID: {partner_id}")
        else:
            # Create new partner
            partner_id = execute_odoo(
                'res.partner', 'create',
                [{
                    'name': partner_name,
                    'customer_rank': 1
                }]
            )
            logger.info(f"Created new partner ID: {partner_id}")

        # Step 2: Find or create product
        product_ids = execute_odoo(
            'product.product', 'search',
            [[('name', '=', product_name)]],
            {'limit': 1}
        )

        if product_ids:
            product_id = product_ids[0]
        else:
            # Create simple product
            product_id = execute_odoo(
                'product.product', 'create',
                [{
                    'name': product_name,
                    'type': 'service',
                    'list_price': amount
                }]
            )
            logger.info(f"Created new product ID: {product_id}")

        # Step 3: Create invoice (account.move)
        invoice_vals = {
            'partner_id': partner_id,
            'move_type': 'out_invoice',  # Customer invoice
            'invoice_date': datetime.now().strftime('%Y-%m-%d'),
            'invoice_date_due': due_date,
            'invoice_line_ids': [(0, 0, {
                'product_id': product_id,
                'name': product_name,
                'quantity': 1,
                'price_unit': amount,
            })]
        }

        invoice_id = execute_odoo('account.move', 'create', [invoice_vals])

        logger.info(f"Successfully created draft invoice ID: {invoice_id}")

        return {
            "success": True,
            "invoice_id": invoice_id,
            "partner_name": partner_name,
            "amount": amount,
            "product_name": product_name,
            "due_date": due_date,
            "state": "draft"
        }

    except Exception as e:
        logger.error(f"Failed to create draft invoice: {e}")
        return {
            "success": False,
            "error": str(e)
        }


async def search_draft_invoices() -> Dict[str, Any]:
    """
    Search for all draft invoices in Odoo.

    Returns:
        Dict with list of draft invoices
    """
    try:
        logger.info("Searching for draft invoices")

        if DRY_RUN:
            logger.info("[DRY_RUN] Returning fake draft invoices")
            return {
                "success": True,
                "count": 2,
                "invoices": [
                    {
                        "id": 12345,
                        "partner_name": "Test Customer 1",
                        "amount_total": 1500.00,
                        "invoice_date": "2026-02-18",
                        "state": "draft"
                    },
                    {
                        "id": 12346,
                        "partner_name": "Test Customer 2",
                        "amount_total": 2500.00,
                        "invoice_date": "2026-02-18",
                        "state": "draft"
                    }
                ],
                "dry_run": True
            }

        # Search for draft invoices
        invoice_ids = execute_odoo(
            'account.move', 'search',
            [[('move_type', '=', 'out_invoice'), ('state', '=', 'draft')]]
        )

        if not invoice_ids:
            logger.info("No draft invoices found")
            return {
                "success": True,
                "count": 0,
                "invoices": []
            }

        # Read invoice details
        invoices = execute_odoo(
            'account.move', 'read',
            [invoice_ids],
            {'fields': ['id', 'partner_id', 'amount_total', 'invoice_date', 'state', 'name']}
        )

        # Format results
        formatted_invoices = []
        for inv in invoices:
            formatted_invoices.append({
                "id": inv['id'],
                "name": inv.get('name', 'Draft'),
                "partner_name": inv['partner_id'][1] if inv.get('partner_id') else 'Unknown',
                "amount_total": inv.get('amount_total', 0),
                "invoice_date": inv.get('invoice_date', ''),
                "state": inv.get('state', 'draft')
            })

        logger.info(f"Found {len(formatted_invoices)} draft invoices")

        return {
            "success": True,
            "count": len(formatted_invoices),
            "invoices": formatted_invoices
        }

    except Exception as e:
        logger.error(f"Failed to search draft invoices: {e}")
        return {
            "success": False,
            "error": str(e)
        }


async def post_invoice(invoice_id: int) -> Dict[str, Any]:
    """
    Post/confirm a draft invoice in Odoo.

    Args:
        invoice_id: ID of the invoice to post

    Returns:
        Dict with success status
    """
    try:
        logger.info(f"Posting invoice ID: {invoice_id}")

        if DRY_RUN:
            logger.info(f"[DRY_RUN] Would post invoice ID: {invoice_id}")
            return {
                "success": True,
                "invoice_id": invoice_id,
                "state": "posted",
                "dry_run": True
            }

        # Post the invoice (action_post method)
        execute_odoo(
            'account.move', 'action_post',
            [[invoice_id]]
        )

        # Read updated invoice
        invoice = execute_odoo(
            'account.move', 'read',
            [[invoice_id]],
            {'fields': ['state', 'name', 'amount_total']}
        )[0]

        logger.info(f"Successfully posted invoice {invoice['name']}")

        return {
            "success": True,
            "invoice_id": invoice_id,
            "invoice_name": invoice['name'],
            "amount_total": invoice['amount_total'],
            "state": invoice['state']
        }

    except Exception as e:
        logger.error(f"Failed to post invoice: {e}")
        return {
            "success": False,
            "error": str(e)
        }


# Initialize MCP server
app = Server("odoo-mcp")


@app.list_tools()
async def list_tools() -> List[Tool]:
    """List available Odoo tools"""
    return [
        Tool(
            name="create_draft_invoice",
            description="Create a draft invoice in Odoo for a customer",
            inputSchema={
                "type": "object",
                "properties": {
                    "partner_name": {
                        "type": "string",
                        "description": "Customer/partner name"
                    },
                    "amount": {
                        "type": "number",
                        "description": "Invoice amount"
                    },
                    "product_name": {
                        "type": "string",
                        "description": "Product or service description"
                    },
                    "due_date": {
                        "type": "string",
                        "description": "Due date in YYYY-MM-DD format"
                    }
                },
                "required": ["partner_name", "amount", "product_name", "due_date"]
            }
        ),
        Tool(
            name="search_draft_invoices",
            description="Search for all draft invoices in Odoo",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="post_invoice",
            description="Post/confirm a draft invoice in Odoo",
            inputSchema={
                "type": "object",
                "properties": {
                    "invoice_id": {
                        "type": "integer",
                        "description": "ID of the invoice to post"
                    }
                },
                "required": ["invoice_id"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> List[TextContent]:
    """Handle tool calls"""
    try:
        if name == "create_draft_invoice":
            result = await create_draft_invoice(
                partner_name=arguments["partner_name"],
                amount=arguments["amount"],
                product_name=arguments["product_name"],
                due_date=arguments["due_date"]
            )
        elif name == "search_draft_invoices":
            result = await search_draft_invoices()
        elif name == "post_invoice":
            result = await post_invoice(
                invoice_id=arguments["invoice_id"]
            )
        else:
            result = {"success": False, "error": f"Unknown tool: {name}"}

        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]

    except Exception as e:
        logger.error(f"Tool execution error: {e}")
        return [TextContent(
            type="text",
            text=json.dumps({"success": False, "error": str(e)}, indent=2)
        )]


async def main():
    """Main entry point"""
    logger.info("Starting Odoo MCP Server")
    logger.info(f"Odoo URL: {ODOO_URL}")
    logger.info(f"Database: {ODOO_DB}")
    logger.info(f"DRY_RUN: {DRY_RUN}")

    # Authenticate on startup
    if not authenticate_odoo():
        logger.error("Failed to authenticate with Odoo")
        if not DRY_RUN:
            sys.exit(1)

    # Run MCP server
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
