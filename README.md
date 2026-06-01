# Self-Documenting Zero-Knowledge MCP Server

An autonomous, zero-knowledge MCP server that introspects a legacy MySQL database and auto-generates tooling with strict security boundaries. Built natively in Python using the official `mcp` SDK (FastMCP) and `mysql-connector-python`.

## Architecture

This project is built around a two-phase architecture:

1. **Introspection (`python -m src.db.introspect`)**: Connects to your MySQL database, maps the schema, infers undocumented relationships from column naming patterns, and generates all SQL templates, MCP tools, and MCP prompts.
2. **Execution (`python -m src.main`)**: The FastMCP server starts with the generated tools and prompts, using a single gateway (`execute_template`) for all database access.

## Zero-Knowledge Security Layer

This server adheres to a strict Zero-Knowledge execution model. The LLM **never** constructs freeform SQL queries.

### Key Security Features

1. **Pre-validated SQL Template Registry**: All SQL queries are hardcoded parameterised templates in `src/db/templates.py`. No arbitrary SQL can be executed.
2. **Parameterized Query Binding**: All user-supplied values are bound via MySQL's `%s` placeholder mechanism — the driver handles escaping, preventing SQL injection.
3. **Execution Guard (`execute_template`)**: A single function in `src/db/execute.py` is the only path to the database, preventing any architectural bypass.
4. **Structured Error Handling**: Database failures return `{"success": false, "error": "..."}` JSON instead of raw exceptions, giving the LLM actionable context without leaking internals.

## Setup Instructions

1. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   # On Windows: venv\Scripts\activate
   # On Unix: source venv/bin/activate
   pip install -r requirements.txt
   ```
2. Copy the example environment file and configure your credentials:
   ```bash
   cp .env.example .env
   ```
3. Set your `DATABASE_URL` in the `.env` file:
   ```
   DATABASE_URL=mysql://user:password@localhost:3306/your_database
   ```
4. Run the introspection script to generate tools, prompts, and templates:
   ```bash
   python -m src.db.introspect
   ```
5. Start the MCP server:
   ```bash
   python -m src.main
   ```

## Testing with MCP Inspector

```bash
npx @modelcontextprotocol/inspector venv\Scripts\python src\main.py
```

## Compatibility

- Supported on **MySQL**.
- Requires Python 3.11+.
