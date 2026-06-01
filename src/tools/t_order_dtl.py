from src.db.execute import execute_template
from mcp.server.fastmcp import FastMCP
from typing import Optional, Any
import json

def register_tools(mcp: FastMCP):
    @mcp.tool()
    def list_t_order_dtl(limit: int = 50, offset: int = 0) -> str:
        """Retrieve a paginated list of rows from the t_order_dtl table."""
        res = execute_template('t_order_dtl_list', [limit, offset], "read", "list_t_order_dtl")
        return json.dumps(res, default=str, indent=2)

    @mcp.tool()
    def get_t_order_dtl_by_id(id: str) -> str:
        """Retrieve a single row from the t_order_dtl table by its primary key."""
        res = execute_template('t_order_dtl_get_by_id', [id], "read", "get_t_order_dtl_by_id")
        return json.dumps(res[0] if res else None, default=str, indent=2)

    @mcp.tool()
    def create_t_order_dtl(id: int, order_id: Optional[int] = None, product_id: Optional[int] = None, qty: Optional[int] = None, unit_price: Optional[float] = None) -> str:
        """Insert a new row into the t_order_dtl table."""
        params = [id, order_id, product_id, qty, unit_price]
        res = execute_template('t_order_dtl_create', params, "write", "create_t_order_dtl")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def update_t_order_dtl(target_id: str, id: int, order_id: Optional[int] = None, product_id: Optional[int] = None, qty: Optional[int] = None, unit_price: Optional[float] = None) -> str:
        """Update an existing row in the t_order_dtl table."""
        params = [id, order_id, product_id, qty, unit_price, target_id]
        res = execute_template('t_order_dtl_update', params, "write", "update_t_order_dtl")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def delete_t_order_dtl(id: str) -> str:
        """Delete a row from the t_order_dtl table."""
        res = execute_template('t_order_dtl_delete', [id], "write", "delete_t_order_dtl")
        return json.dumps(res, indent=2)
