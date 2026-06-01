from src.db.execute import execute_template
from mcp.server.fastmcp import FastMCP
from typing import Optional, Any
import json

def register_tools(mcp: FastMCP):
    @mcp.tool()
    def list_cust_mst(limit: int = 50, offset: int = 0) -> str:
        """Retrieve a paginated list of rows from the cust_mst table."""
        res = execute_template('cust_mst_list', [limit, offset], "read", "list_cust_mst")
        return json.dumps(res, default=str, indent=2)

    @mcp.tool()
    def get_cust_mst_by_id(id: str) -> str:
        """Retrieve a single row from the cust_mst table by its primary key."""
        res = execute_template('cust_mst_get_by_id', [id], "read", "get_cust_mst_by_id")
        return json.dumps(res[0] if res else None, default=str, indent=2)

    @mcp.tool()
    def create_cust_mst(id: int, city: Optional[str] = None, customer_name: Optional[str] = None, customer_type: Optional[str] = None) -> str:
        """Insert a new row into the cust_mst table."""
        params = [city, customer_name, customer_type, id]
        res = execute_template('cust_mst_create', params, "write", "create_cust_mst")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def update_cust_mst(target_id: str, id: int, city: Optional[str] = None, customer_name: Optional[str] = None, customer_type: Optional[str] = None) -> str:
        """Update an existing row in the cust_mst table."""
        params = [city, customer_name, customer_type, id, target_id]
        res = execute_template('cust_mst_update', params, "write", "update_cust_mst")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def delete_cust_mst(id: str) -> str:
        """Delete a row from the cust_mst table."""
        res = execute_template('cust_mst_delete', [id], "write", "delete_cust_mst")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def search_cust_mst(query: str) -> str:
        """Search across string columns in the cust_mst table."""
        res = execute_template('cust_mst_search', [query+'%', query+'%', query+'%'], "read", "search_cust_mst")
        return json.dumps(res, default=str, indent=2)
