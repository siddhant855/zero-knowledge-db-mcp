from mcp.server.fastmcp import FastMCP
def register_all_prompts(mcp: FastMCP):
    pass
    from . import joins
    joins.register_joins(mcp)
    from . import overview
    overview.register_overview(mcp)
