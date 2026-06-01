from src.db.execute import execute_template
from mcp.server.fastmcp import FastMCP
from typing import Optional, Any
import json

def register_tools(mcp: FastMCP):
    @mcp.tool()
    def list_prod_mst(limit: int = 50, offset: int = 0) -> str:
        """Retrieve a paginated list of rows from the prod_mst table."""
        res = execute_template('prod_mst_list', [limit, offset], "read", "list_prod_mst")
        return json.dumps(res, default=str, indent=2)

    @mcp.tool()
    def get_prod_mst_by_id(id: str) -> str:
        """Retrieve a single row from the prod_mst table by its primary key."""
        res = execute_template('prod_mst_get_by_id', [id], "read", "get_prod_mst_by_id")
        return json.dumps(res[0] if res else None, default=str, indent=2)

    @mcp.tool()
    def create_prod_mst(id: int, category_id: Optional[int] = None, price: Optional[float] = None, prod_nm: Optional[str] = None, supplier_id: Optional[int] = None) -> str:
        """Insert a new row into the prod_mst table."""
        params = [category_id, id, price, prod_nm, supplier_id]
        res = execute_template('prod_mst_create', params, "write", "create_prod_mst")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def update_prod_mst(target_id: str, id: int, category_id: Optional[int] = None, price: Optional[float] = None, prod_nm: Optional[str] = None, supplier_id: Optional[int] = None) -> str:
        """Update an existing row in the prod_mst table."""
        params = [category_id, id, price, prod_nm, supplier_id, target_id]
        res = execute_template('prod_mst_update', params, "write", "update_prod_mst")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def delete_prod_mst(id: str) -> str:
        """Delete a row from the prod_mst table."""
        res = execute_template('prod_mst_delete', [id], "write", "delete_prod_mst")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def search_prod_mst(query: str) -> str:
        """Search across string columns in the prod_mst table."""
        res = execute_template('prod_mst_search', [query+'%'], "read", "search_prod_mst")
        return json.dumps(res, default=str, indent=2)
