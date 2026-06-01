from mcp.server.fastmcp import FastMCP
def register_all_tools(mcp: FastMCP):
    pass
    from . import category_ref
    category_ref.register_tools(mcp)
    from . import cust_mst
    cust_mst.register_tools(mcp)
    from . import invoice_hdr
    invoice_hdr.register_tools(mcp)
    from . import payment_hist
    payment_hist.register_tools(mcp)
    from . import prod_mst
    prod_mst.register_tools(mcp)
    from . import supplier_ref
    supplier_ref.register_tools(mcp)
    from . import t_order_dtl
    t_order_dtl.register_tools(mcp)
    from . import t_order_hdr
    t_order_hdr.register_tools(mcp)
    from . import tbl_usr
    tbl_usr.register_tools(mcp)
