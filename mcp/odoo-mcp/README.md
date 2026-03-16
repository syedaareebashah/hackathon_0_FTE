# Odoo MCP Server

Python MCP server for Odoo Community integration via XML-RPC.

## Configuration

Set environment variables:
```bash
ODOO_URL=http://localhost:8069
ODOO_DB=ai_employee_db
ODOO_USERNAME=admin
ODOO_PASSWORD=admin123
DRY_RUN=false
```

## Installation

```bash
pip install mcp
```

## Usage

Add to Claude config:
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

## Tools

- **create_draft_invoice**: Create draft invoice in Odoo
- **search_draft_invoices**: List all draft invoices
- **post_invoice**: Post/confirm invoice

## Logs

Check `odoo_mcp.log` for execution logs.
