from src.db.execute import execute_template
from mcp.server.fastmcp import FastMCP
from typing import Optional, Any
import json

def register_tools(mcp: FastMCP):
    @mcp.tool()
    def list_tbl_usr(limit: int = 50, offset: int = 0) -> str:
        """Retrieve a paginated list of rows from the tbl_usr table."""
        res = execute_template('tbl_usr_list', [limit, offset], "read", "list_tbl_usr")
        return json.dumps(res, default=str, indent=2)

    @mcp.tool()
    def get_tbl_usr_by_id(id: str) -> str:
        """Retrieve a single row from the tbl_usr table by its primary key."""
        res = execute_template('tbl_usr_get_by_id', [id], "read", "get_tbl_usr_by_id")
        return json.dumps(res[0] if res else None, default=str, indent=2)

    @mcp.tool()
    def create_tbl_usr(id: int, crt_dt: Optional[str] = None, mail_addr: Optional[str] = None, ph_no: Optional[str] = None, usr_nm: Optional[str] = None) -> str:
        """Insert a new row into the tbl_usr table."""
        params = [crt_dt, id, mail_addr, ph_no, usr_nm]
        res = execute_template('tbl_usr_create', params, "write", "create_tbl_usr")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def update_tbl_usr(target_id: str, id: int, crt_dt: Optional[str] = None, mail_addr: Optional[str] = None, ph_no: Optional[str] = None, usr_nm: Optional[str] = None) -> str:
        """Update an existing row in the tbl_usr table."""
        params = [crt_dt, id, mail_addr, ph_no, usr_nm, target_id]
        res = execute_template('tbl_usr_update', params, "write", "update_tbl_usr")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def delete_tbl_usr(id: str) -> str:
        """Delete a row from the tbl_usr table."""
        res = execute_template('tbl_usr_delete', [id], "write", "delete_tbl_usr")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def search_tbl_usr(query: str) -> str:
        """Search across string columns in the tbl_usr table."""
        res = execute_template('tbl_usr_search', [query+'%', query+'%', query+'%'], "read", "search_tbl_usr")
        return json.dumps(res, default=str, indent=2)
