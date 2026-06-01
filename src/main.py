import os
import json
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv

load_dotenv()

# Phase 5: MCP Server Wiring
mcp = FastMCP("self-documenting-zero-knowledge-mcp-server")

try:
    from src.tools import register_all_tools
    register_all_tools(mcp)
except ImportError:
    print("Warning: Tools not generated yet. Run 'python src/db/introspect.py' first.")

try:
    from src.prompts import register_all_prompts
    register_all_prompts(mcp)
except ImportError:
    print("Warning: Prompts not generated yet. Run 'python src/db/introspect.py' first.")



if __name__ == "__main__":
    # Runs the server using stdio transport by default
    print("Starting Self-Documenting Zero-Knowledge MCP Server via stdio...", flush=True)
    mcp.run()
