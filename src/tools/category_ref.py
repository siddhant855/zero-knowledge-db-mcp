from src.db.execute import execute_template
from mcp.server.fastmcp import FastMCP
from typing import Optional, Any
import json

def register_tools(mcp: FastMCP):
    @mcp.tool()
    def list_category_ref(limit: int = 50, offset: int = 0) -> str:
        """Retrieve a paginated list of rows from the category_ref table."""
        res = execute_template('category_ref_list', [limit, offset], "read", "list_category_ref")
        return json.dumps(res, default=str, indent=2)

    @mcp.tool()
    def get_category_ref_by_id(id: str) -> str:
        """Retrieve a single row from the category_ref table by its primary key."""
        res = execute_template('category_ref_get_by_id', [id], "read", "get_category_ref_by_id")
        return json.dumps(res[0] if res else None, default=str, indent=2)

    @mcp.tool()
    def create_category_ref(id: int, category_name: Optional[str] = None) -> str:
        """Insert a new row into the category_ref table."""
        params = [category_name, id]
        res = execute_template('category_ref_create', params, "write", "create_category_ref")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def update_category_ref(target_id: str, id: int, category_name: Optional[str] = None) -> str:
        """Update an existing row in the category_ref table."""
        params = [category_name, id, target_id]
        res = execute_template('category_ref_update', params, "write", "update_category_ref")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def delete_category_ref(id: str) -> str:
        """Delete a row from the category_ref table."""
        res = execute_template('category_ref_delete', [id], "write", "delete_category_ref")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def search_category_ref(query: str) -> str:
        """Search across string columns in the category_ref table."""
        res = execute_template('category_ref_search', [query+'%'], "read", "search_category_ref")
        return json.dumps(res, default=str, indent=2)
