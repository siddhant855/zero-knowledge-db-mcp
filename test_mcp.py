from mcp.server.fastmcp import FastMCP
import asyncio

mcp = FastMCP("test")

from src.prompts import register_all_prompts
register_all_prompts(mcp)

async def test():
    req = await mcp.list_prompts()
    for p in req:
        print("PROMPT:", p.name)

asyncio.run(test())
