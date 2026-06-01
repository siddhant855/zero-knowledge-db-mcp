from mcp.server.fastmcp import FastMCP
from mcp.types import PromptMessage, TextContent

def register_overview(mcp: FastMCP):

    @mcp.prompt(name="schema_overview", description="Master schema overview")
    def prompt_schema_overview() -> list[PromptMessage]:
        return [
            PromptMessage(
                role="user",
                content=TextContent(
                    type="text",
                    text="""Domain Model Overview:\n- category_ref: Stores category_ref records. (~1 rows)\n- cust_mst: Stores cust_mst records. (~2 rows)\n- invoice_hdr: Stores invoice_hdr records. (~1 rows)\n- payment_hist: Stores payment_hist records. (~1 rows)\n- prod_mst: Stores prod_mst records. (~2 rows)\n- supplier_ref: Stores supplier_ref records. (~1 rows)\n- t_order_dtl: Stores t_order_dtl records. (~2 rows)\n- t_order_hdr: Stores t_order_hdr records. (~2 rows)\n- tbl_usr: Stores tbl_usr records. (~0 rows)\n"""
                )
            )
        ]
