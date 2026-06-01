import asyncio
from src.main import mcp

async def test():
    req = await mcp.list_prompts()
    print("TOTAL PROMPTS IN MAIN.PY:", len(req))
    for p in req:
        print("PROMPT:", p.name)

asyncio.run(test())
