from src.db.execute import execute_template
from mcp.server.fastmcp import FastMCP
from typing import Optional, Any
import json

def register_tools(mcp: FastMCP):
    @mcp.tool()
    def list_invoice_hdr(limit: int = 50, offset: int = 0) -> str:
        """Retrieve a paginated list of rows from the invoice_hdr table."""
        res = execute_template('invoice_hdr_list', [limit, offset], "read", "list_invoice_hdr")
        return json.dumps(res, default=str, indent=2)

    @mcp.tool()
    def get_invoice_hdr_by_id(id: str) -> str:
        """Retrieve a single row from the invoice_hdr table by its primary key."""
        res = execute_template('invoice_hdr_get_by_id', [id], "read", "get_invoice_hdr_by_id")
        return json.dumps(res[0] if res else None, default=str, indent=2)

    @mcp.tool()
    def create_invoice_hdr(id: int, invoice_amt: Optional[float] = None, invoice_dt: Optional[str] = None, order_id: Optional[int] = None) -> str:
        """Insert a new row into the invoice_hdr table."""
        params = [id, invoice_amt, invoice_dt, order_id]
        res = execute_template('invoice_hdr_create', params, "write", "create_invoice_hdr")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def update_invoice_hdr(target_id: str, id: int, invoice_amt: Optional[float] = None, invoice_dt: Optional[str] = None, order_id: Optional[int] = None) -> str:
        """Update an existing row in the invoice_hdr table."""
        params = [id, invoice_amt, invoice_dt, order_id, target_id]
        res = execute_template('invoice_hdr_update', params, "write", "update_invoice_hdr")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def delete_invoice_hdr(id: str) -> str:
        """Delete a row from the invoice_hdr table."""
        res = execute_template('invoice_hdr_delete', [id], "write", "delete_invoice_hdr")
        return json.dumps(res, indent=2)
