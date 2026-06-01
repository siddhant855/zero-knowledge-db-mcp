from src.db.execute import execute_template
from mcp.server.fastmcp import FastMCP
from typing import Optional, Any
import json

def register_tools(mcp: FastMCP):
    @mcp.tool()
    def list_supplier_ref(limit: int = 50, offset: int = 0) -> str:
        """Retrieve a paginated list of rows from the supplier_ref table."""
        res = execute_template('supplier_ref_list', [limit, offset], "read", "list_supplier_ref")
        return json.dumps(res, default=str, indent=2)

    @mcp.tool()
    def get_supplier_ref_by_id(id: str) -> str:
        """Retrieve a single row from the supplier_ref table by its primary key."""
        res = execute_template('supplier_ref_get_by_id', [id], "read", "get_supplier_ref_by_id")
        return json.dumps(res[0] if res else None, default=str, indent=2)

    @mcp.tool()
    def create_supplier_ref(id: int, city: Optional[str] = None, supplier_name: Optional[str] = None) -> str:
        """Insert a new row into the supplier_ref table."""
        params = [city, id, supplier_name]
        res = execute_template('supplier_ref_create', params, "write", "create_supplier_ref")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def update_supplier_ref(target_id: str, id: int, city: Optional[str] = None, supplier_name: Optional[str] = None) -> str:
        """Update an existing row in the supplier_ref table."""
        params = [city, id, supplier_name, target_id]
        res = execute_template('supplier_ref_update', params, "write", "update_supplier_ref")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def delete_supplier_ref(id: str) -> str:
        """Delete a row from the supplier_ref table."""
        res = execute_template('supplier_ref_delete', [id], "write", "delete_supplier_ref")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def search_supplier_ref(query: str) -> str:
        """Search across string columns in the supplier_ref table."""
        res = execute_template('supplier_ref_search', [query+'%', query+'%'], "read", "search_supplier_ref")
        return json.dumps(res, default=str, indent=2)
