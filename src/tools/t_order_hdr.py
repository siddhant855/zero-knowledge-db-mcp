from src.db.execute import execute_template
from mcp.server.fastmcp import FastMCP
from typing import Optional, Any
import json

def register_tools(mcp: FastMCP):
    @mcp.tool()
    def list_t_order_hdr(limit: int = 50, offset: int = 0) -> str:
        """Retrieve a paginated list of rows from the t_order_hdr table."""
        res = execute_template('t_order_hdr_list', [limit, offset], "read", "list_t_order_hdr")
        return json.dumps(res, default=str, indent=2)

    @mcp.tool()
    def get_t_order_hdr_by_id(id: str) -> str:
        """Retrieve a single row from the t_order_hdr table by its primary key."""
        res = execute_template('t_order_hdr_get_by_id', [id], "read", "get_t_order_hdr_by_id")
        return json.dumps(res[0] if res else None, default=str, indent=2)

    @mcp.tool()
    def create_t_order_hdr(id: int, customer_id: Optional[int] = None, order_dt: Optional[str] = None, order_status: Optional[str] = None, total_amt: Optional[float] = None) -> str:
        """Insert a new row into the t_order_hdr table."""
        params = [customer_id, id, order_dt, order_status, total_amt]
        res = execute_template('t_order_hdr_create', params, "write", "create_t_order_hdr")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def update_t_order_hdr(target_id: str, id: int, customer_id: Optional[int] = None, order_dt: Optional[str] = None, order_status: Optional[str] = None, total_amt: Optional[float] = None) -> str:
        """Update an existing row in the t_order_hdr table."""
        params = [customer_id, id, order_dt, order_status, total_amt, target_id]
        res = execute_template('t_order_hdr_update', params, "write", "update_t_order_hdr")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def delete_t_order_hdr(id: str) -> str:
        """Delete a row from the t_order_hdr table."""
        res = execute_template('t_order_hdr_delete', [id], "write", "delete_t_order_hdr")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def search_t_order_hdr(query: str) -> str:
        """Search across string columns in the t_order_hdr table."""
        res = execute_template('t_order_hdr_search', [query+'%'], "read", "search_t_order_hdr")
        return json.dumps(res, default=str, indent=2)
