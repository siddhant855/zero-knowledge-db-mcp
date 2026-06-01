from src.db.execute import execute_template
from mcp.server.fastmcp import FastMCP
from typing import Optional, Any
import json

def register_tools(mcp: FastMCP):
    @mcp.tool()
    def list_payment_hist(limit: int = 50, offset: int = 0) -> str:
        """Retrieve a paginated list of rows from the payment_hist table."""
        res = execute_template('payment_hist_list', [limit, offset], "read", "list_payment_hist")
        return json.dumps(res, default=str, indent=2)

    @mcp.tool()
    def get_payment_hist_by_id(id: str) -> str:
        """Retrieve a single row from the payment_hist table by its primary key."""
        res = execute_template('payment_hist_get_by_id', [id], "read", "get_payment_hist_by_id")
        return json.dumps(res[0] if res else None, default=str, indent=2)

    @mcp.tool()
    def create_payment_hist(id: int, invoice_id: Optional[int] = None, payment_amt: Optional[float] = None, payment_dt: Optional[str] = None) -> str:
        """Insert a new row into the payment_hist table."""
        params = [id, invoice_id, payment_amt, payment_dt]
        res = execute_template('payment_hist_create', params, "write", "create_payment_hist")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def update_payment_hist(target_id: str, id: int, invoice_id: Optional[int] = None, payment_amt: Optional[float] = None, payment_dt: Optional[str] = None) -> str:
        """Update an existing row in the payment_hist table."""
        params = [id, invoice_id, payment_amt, payment_dt, target_id]
        res = execute_template('payment_hist_update', params, "write", "update_payment_hist")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def delete_payment_hist(id: str) -> str:
        """Delete a row from the payment_hist table."""
        res = execute_template('payment_hist_delete', [id], "write", "delete_payment_hist")
        return json.dumps(res, indent=2)
