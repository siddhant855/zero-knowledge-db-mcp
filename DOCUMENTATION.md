# Self-Documenting Zero-Knowledge MCP Server — Technical Documentation

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Problem Statement](#2-problem-statement)
3. [Approach & Architecture](#3-approach--architecture)
4. [Tools & Frameworks — Selection Rationale](#4-tools--frameworks--selection-rationale)
5. [Project Structure](#5-project-structure)
6. [Core Components — Deep Dive](#6-core-components--deep-dive)
7. [Data Flow & Execution Pipeline](#7-data-flow--execution-pipeline)
8. [Security Model](#8-security-model)
9. [Inferred Relationship Engine](#9-inferred-relationship-engine)
10. [Auto-Generated Artifacts](#10-auto-generated-artifacts)
11. [Setup & Usage](#11-setup--usage)
12. [Design Decisions & Trade-offs](#12-design-decisions--trade-offs)
13. [Future Improvements](#13-future-improvements)

---

## 1. Project Overview

This project implements a **Self-Documenting Zero-Knowledge MCP Server** that connects any LLM to a MySQL database with **zero manual tool authoring**. The server introspects a live database at build time, auto-generates every tool, prompt, and SQL template it needs, and then serves them over the MCP standard stdio transport.

The result: point the server at any MySQL database, run one command, and an LLM can immediately list, search, create, update, and delete records across every table — plus it receives contextual prompts explaining how tables relate to each other.

---

## 2. Problem Statement

Legacy databases are often poorly documented. They feature:

- **Abbreviated table names** like `cust_mst`, `t_order_dtl`, `tbl_usr` that are opaque to an LLM.
- **Missing foreign key constraints** — relationships exist by convention (e.g. `customer_id` in the orders table) but were never declared as formal `FOREIGN KEY` constraints.
- **No API layer** — the data is locked inside raw SQL tables with no REST or GraphQL layer for an LLM to call.

The goal was to build a server that **autonomously bridges this gap**: introspect the schema, infer the undocumented relationships, and expose everything as a clean MCP interface — without requiring any manual configuration per table.

---

## 3. Approach & Architecture

The system follows a **two-phase architecture**:

### Phase 1: Build-Time Introspection (Offline)

```
┌─────────────────────────────────────────────────────────┐
│                    introspect.py                        │
│                                                         │
│  1. Connect to MySQL via DATABASE_URL                   │
│  2. Query information_schema for all tables             │
│  3. Extract columns, types, constraints per table       │
│  4. Infer implicit FK relationships from column names   │
│  5. Generate:                                           │
│     ├── src/db/templates.py   (SQL templates)           │
│     ├── src/tools/*.py        (MCP tool handlers)       │
│     └── src/prompts/*.py      (MCP prompt definitions)  │
└─────────────────────────────────────────────────────────┘
```

### Phase 2: Runtime MCP Server (Online)

```
┌──────────────┐     stdio      ┌──────────────────────┐
│  LLM Client  │ ◄────────────► │  main.py (ZK-MCP)    │
│  (Claude,    │                │                      │
│   Inspector) │                │  ┌─ tools/*.py       │
│              │                │  ├─ prompts/*.py     │
│              │                │  └─ db/execute.py    │
└──────────────┘                │        │             │
                                │        ▼             │
                                │  ┌───────────┐      │
                                │  │   MySQL    │      │
                                │  │  Database  │      │
                                │  └───────────┘      │
                                └──────────────────────┘
```

This separation means the introspection (which is slow and connects to `information_schema`) runs **once**, and the runtime server (which handles LLM requests) is fast because it only uses pre-generated, pre-validated SQL templates.

---

## 4. Tools & Frameworks — Selection Rationale

### 4.1 MCP SDK (`mcp` — FastMCP)

| Aspect | Detail |
|--------|--------|
| **What it is** | The official Python SDK for the Model Context Protocol, published by Anthropic. |
| **Why chosen** | MCP is the emerging open standard for connecting LLMs to external data. FastMCP provides a decorator-based API (`@mcp.tool()`, `@mcp.prompt()`) that maps perfectly onto our code-generation strategy — we generate Python files with decorated functions. |
| **Alternative considered** | Building a raw JSON-RPC server. Rejected because it would mean reimplementing MCP's handshake, capability negotiation, and transport layer from scratch. |

### 4.2 MySQL Connector (`mysql-connector-python`)

| Aspect | Detail |
|--------|--------|
| **What it is** | Oracle's official pure-Python MySQL driver. |
| **Why chosen** | (1) Pure Python — no C compilation needed, so it installs cleanly on Windows without `mysqlclient` or `libmysqlclient` dependency headaches. (2) Supports parameterized queries with `%s` placeholders natively, which is critical for SQL injection prevention. (3) The `dictionary=True` cursor mode returns rows as `dict` objects, making JSON serialization trivial. |
| **Alternative considered** | `PyMySQL` — functionally similar but less actively maintained by Oracle. `SQLAlchemy` — too heavy; we don't need an ORM since we're generating raw SQL templates. |

### 4.3 Jinja2 (Template Engine)

| Aspect | Detail |
|--------|--------|
| **What it is** | The industry-standard Python template engine. |
| **Why chosen** | Our tool files (`src/tools/*.py`) are auto-generated Python code. Early iterations used f-strings for code generation, but this was **fragile**: column names with spaces, reserved Python keywords, or special characters would silently produce invalid Python. Jinja2 provides a clean separation between the template skeleton and the per-table data, making the generation logic readable, maintainable, and safe. |
| **Alternative considered** | Raw f-strings (used initially, then replaced after encountering `SyntaxError` bugs in generated code). `string.Template` — too limited; lacks conditionals like `{% if has_search %}` which we need to optionally generate search tools. |

### 4.4 python-dotenv

| Aspect | Detail |
|--------|--------|
| **What it is** | Loads environment variables from a `.env` file. |
| **Why chosen** | The `DATABASE_URL` connection string contains credentials. Hardcoding it is a security anti-pattern. `python-dotenv` lets us store it in a `.env` file that stays out of version control (`.gitignore`), while keeping the code clean with a single `os.getenv("DATABASE_URL")` call. |

### 4.5 Pydantic

| Aspect | Detail |
|--------|--------|
| **What it is** | Data validation library (transitive dependency of FastMCP). |
| **Why chosen** | Required by the MCP SDK internally. FastMCP uses Pydantic models to validate tool inputs and serialize prompt responses. We don't use it directly in our code, but it's a runtime dependency. |

### 4.6 Python Standard Library

We intentionally use the standard library for several concerns rather than adding dependencies:

- **`json`** — Serializing database query results to JSON strings for MCP tool responses.
- **`os`** / **`os.path`** — File system operations for writing generated tool/prompt files.
- **`urllib.parse`** — Parsing the `DATABASE_URL` connection string into host/port/user/password/database components.
- **`re`** — Sanitizing column names into valid Python identifiers during code generation.
- **`keyword`** — Detecting Python reserved words (like `class`, `return`) to avoid generating invalid function parameter names.
- **`logging`** — Structured logging during introspection.

---

## 5. Project Structure

```
eskillveda/
├── .env                          # DATABASE_URL (not committed)
├── .env.example                  # Template for .env
├── requirements.txt              # Python dependencies
│
├── src/
│   ├── main.py                   # MCP server entry point
│   │
│   ├── db/
│   │   ├── introspect.py         # Schema introspection & code generation engine
│   │   ├── execute.py            # Centralised SQL execution guard
│   │   └── templates.py          # [AUTO-GENERATED] SQL template registry
│   │
│   ├── tools/
│   │   ├── __init__.py           # [AUTO-GENERATED] Tool registration router
│   │   ├── category_ref.py       # [AUTO-GENERATED] CRUD+search tools
│   │   ├── cust_mst.py           # [AUTO-GENERATED]
│   │   ├── invoice_hdr.py        # [AUTO-GENERATED]
│   │   ├── payment_hist.py       # [AUTO-GENERATED]
│   │   ├── prod_mst.py           # [AUTO-GENERATED]
│   │   ├── supplier_ref.py       # [AUTO-GENERATED]
│   │   ├── t_order_dtl.py        # [AUTO-GENERATED]
│   │   ├── t_order_hdr.py        # [AUTO-GENERATED]
│   │   └── tbl_usr.py            # [AUTO-GENERATED]
│   │
│   └── prompts/
│       ├── __init__.py           # [AUTO-GENERATED] Prompt registration router
│       ├── joins.py              # [AUTO-GENERATED] Table relationship prompts
│       └── overview.py           # [AUTO-GENERATED] Schema overview prompt
```

Files marked `[AUTO-GENERATED]` are produced by `introspect.py` and should **never be edited manually** — they will be overwritten on the next introspection run.

---

## 6. Core Components — Deep Dive

### 6.1 `src/db/introspect.py` — The Introspection Engine

This is the heart of the system. It performs four distinct jobs:

#### Job 1: Schema Discovery

Queries MySQL's `information_schema` to discover:
- All base tables in the current database
- For each table: column names, data types, nullability
- For each table: constraint metadata (PRIMARY KEY, FOREIGN KEY)
- Estimated row counts (from `information_schema.tables.table_rows`)

#### Job 2: Relationship Inference

For legacy databases without formal FK constraints, the engine infers relationships using a **multi-stage matching pipeline**:

1. **Column name heuristic**: Any column ending in `_id` is treated as a potential foreign key (e.g. `customer_id`).
2. **Table name normalisation**: Strips common prefixes (`tbl_`, `t_`, `mst_`) and suffixes (`_mst`, `_hdr`, `_dtl`, `_ref`, `_hist`) to extract the semantic entity name.
3. **Abbreviation expansion**: Maps common legacy abbreviations (`cust` → `customer`, `prod` → `product`, `ord` → `order`, etc.).
4. **Confidence-scored matching**: Compares the expanded column entity against all other table base names using three tiers:
   - **0.95** — Exact raw table name match
   - **0.85** — Expanded base name match
   - **0.60** — Partial prefix match
5. **Deduplication**: Skips any relationship that already exists as a formal `FOREIGN KEY` constraint.

#### Job 3: SQL Template Generation

Produces `src/db/templates.py` containing a flat Python dictionary of pre-validated SQL strings. For each table, it generates six template keys:

| Template Key | SQL Pattern | Purpose |
|---|---|---|
| `{table}_list` | `SELECT * FROM ... LIMIT %s OFFSET %s` | Paginated listing |
| `{table}_get_by_id` | `SELECT * FROM ... WHERE pk = %s` | Single-row fetch |
| `{table}_create` | `INSERT INTO ... VALUES (...)` | Row insertion |
| `{table}_update` | `UPDATE ... SET ... WHERE pk = %s` | Row mutation |
| `{table}_delete` | `DELETE FROM ... WHERE pk = %s` | Row removal |
| `{table}_search` | `SELECT * FROM ... WHERE col LIKE %s` | Text search (only for tables with string columns) |

#### Job 4: Tool & Prompt Code Generation

Uses Jinja2 templates to generate Python source files. Key techniques:
- **Identifier sanitisation**: `re.sub(r'\W|^(?=\d)', '_', name)` converts any column name to a valid Python identifier.
- **Keyword collision avoidance**: Checks `keyword.iskeyword()` and appends `_` if a column name collides with a Python reserved word.
- **Argument ordering**: Mandatory parameters are placed before optional ones in generated function signatures to avoid `SyntaxError`.
- **Primary key deconfliction**: Update tools prefix the target PK parameter with `target_` (e.g., `target_id`) to prevent a namespace collision when the PK is also a column being updated.

---

### 6.2 `src/db/execute.py` — The Execution Guard

This module is the **single execution path** to the database. No tool ever constructs or runs SQL directly. The architecture enforces this by design:

```python
def execute_template(template_name, params, role, calling_tool):
    template_sql = TEMPLATES.get(template_name)  # ← Lookup from registry
    if not template_sql:
        raise ValueError(...)                     # ← Unknown template = blocked

    cursor.execute(template_sql, tuple(params))   # ← Parameterized binding
```

**Key properties**:

1. **Template registry gating**: Only SQL strings that were generated during introspection and written to `templates.py` can ever be executed. There is no way for an LLM to inject arbitrary SQL.
2. **Parameterized queries**: All user-supplied values are bound via MySQL's `%s` placeholder mechanism — the database driver handles escaping, preventing SQL injection.
3. **Role-based commit control**: If `role == "write"`, the connection is committed. If `role == "read"`, only `fetchall()` is called. A write tool cannot accidentally skip the commit, and a read tool cannot accidentally mutate.
4. **Structured error handling**: On any database exception, the function returns a JSON object `{"success": false, "error": "..."}` rather than raising an unhandled exception. This prevents raw stack traces from leaking to the LLM and gives it actionable error context.

---

### 6.3 `src/main.py` — The Server Entry Point

Minimal wiring file that:
1. Loads environment variables from `.env`
2. Creates a `FastMCP` server instance
3. Imports and registers all auto-generated tools and prompts
4. Runs the server over stdio transport

The `try/except ImportError` guards allow `main.py` to start gracefully even if the generated files don't exist yet — it simply warns the user to run introspection first.

---

## 7. Data Flow & Execution Pipeline

Here is the complete lifecycle of an LLM request, from user question to database result:

```
User: "Show me all orders"
        │
        ▼
┌─────────────────────┐
│   LLM (e.g. Claude) │  Decides to call tool: list_t_order_hdr(limit=50)
└────────┬────────────┘
         │ MCP tool/call
         ▼
┌─────────────────────────────────────────────────┐
│  src/tools/t_order_hdr.py :: list_t_order_hdr() │
│                                                  │
│  Calls: execute_template(                        │
│           't_order_hdr_list',                    │
│           [50, 0],                               │
│           "read",                                │
│           "list_t_order_hdr"                     │
│         )                                        │
└────────┬────────────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────────────┐
│  src/db/execute.py :: execute_template()         │
│                                                   │
│  1. Lookup 't_order_hdr_list' in TEMPLATES dict  │
│     → "SELECT * FROM `t_order_hdr` LIMIT %s      │
│         OFFSET %s"                                │
│  2. Open MySQL connection                         │
│  3. cursor.execute(sql, (50, 0))                  │
│  4. Return cursor.fetchall()                      │
└────────┬─────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────┐
│  Tool returns JSON string to LLM:               │
│  [                                               │
│    {"id": 1, "customer_id": 2, "order_dt": ...} │
│    {"id": 2, "customer_id": 1, "order_dt": ...} │
│  ]                                               │
└─────────────────────────────────────────────────┘
         │
         ▼
   LLM formats a natural-language answer for the user.
```

---

## 8. Security Model

### 8.1 SQL Injection Prevention

The system uses a **defence-in-depth** strategy with two independent barriers:

| Layer | Mechanism | What it prevents |
|---|---|---|
| **Template registry** | Only pre-generated SQL strings from `TEMPLATES` dict can execute | LLM cannot construct arbitrary SQL |
| **Parameterized binding** | `cursor.execute(sql, tuple(params))` — values are never string-interpolated into SQL | Even if a user's data contains SQL fragments, they are treated as literal values |

### 8.2 No Raw SQL Execution Path

There is no function anywhere in the codebase that accepts a raw SQL string from the LLM. The architecture makes arbitrary SQL execution **structurally impossible** — not just "discouraged," but physically absent from the code.

### 8.3 Credential Isolation

Database credentials are stored in `.env` (excluded from version control) and accessed via `os.getenv("DATABASE_URL")`. They never appear in generated code or log output.

---

## 9. Inferred Relationship Engine

This is the most technically interesting component. Legacy databases often encode relationships implicitly through naming conventions rather than formal `FOREIGN KEY` constraints.

### Algorithm

```
For each table T:
    For each column C in T:
        If C ends with '_id':
            entity = C without '_id'        (e.g. 'customer_id' → 'customer')
            expanded = expand(entity)        (e.g. 'cust' → 'customer')

            For each other table T2:
                base = normalize(T2)         (e.g. 'cust_mst' → 'customer')

                Score match:
                    T2 == entity exactly?                → 0.95
                    base == expanded?                    → 0.85
                    base starts with expanded (or v.v.)? → 0.60

            If best score ≥ 0.60 and no existing FK constraint:
                Record inferred relationship with confidence score
```

### Normalisation Pipeline

| Input | After `normalize_table_name()` | After `expand_abbreviations()` |
|---|---|---|
| `cust_mst` | `cust` | `customer` |
| `t_order_dtl` | `order` | `order` |
| `tbl_usr` | `usr` | `user` |
| `supplier_ref` | `supplier` | `supplier` |
| `prod_mst` | `prod` | `product` |

### Example Inference Results

| Source Table | Column | Inferred Target | Confidence |
|---|---|---|---|
| `t_order_hdr` | `customer_id` | `cust_mst` | 0.85 |
| `t_order_dtl` | `order_id` | `t_order_hdr` | 0.85 |
| `t_order_dtl` | `product_id` | `prod_mst` | 0.85 |
| `invoice_hdr` | `order_id` | `t_order_dtl` | 0.85 |
| `payment_hist` | `invoice_id` | `invoice_hdr` | 0.85 |
| `prod_mst` | `category_id` | `category_ref` | 0.85 |
| `prod_mst` | `supplier_id` | `supplier_ref` | 0.85 |

These inferred relationships are surfaced as MCP prompts containing canonical SQL JOIN examples, enabling the LLM to combine data across tables without any prior training on this specific schema.

---

## 10. Auto-Generated Artifacts

### 10.1 Per-Table Tools (54 tools across 9 tables)

Each table gets up to 6 MCP tools:

| Tool | Signature Example | Description |
|---|---|---|
| `list_{table}` | `list_cust_mst(limit=50, offset=0)` | Paginated SELECT * |
| `get_{table}_by_id` | `get_cust_mst_by_id(id)` | Single row by PK |
| `create_{table}` | `create_cust_mst(id, city=None, ...)` | INSERT with typed params |
| `update_{table}` | `update_cust_mst(target_id, id, ...)` | UPDATE with PK targeting |
| `delete_{table}` | `delete_cust_mst(id)` | DELETE by PK |
| `search_{table}` | `search_cust_mst(query)` | LIKE search across string columns |

### 10.2 Prompts (8 prompts)

| Prompt | Content |
|---|---|
| `schema_overview` | Lists all tables with their purpose and approximate row counts |
| `join_{A}_{B}` (×7) | Describes the relationship between two tables, includes the confidence score, canonical JOIN SQL, and a usage hint for the LLM |

---

## 11. Setup & Usage

### Prerequisites

- Python 3.11+
- A running MySQL server
- Access credentials to the target database

### Installation

```bash
# Clone the project
cd eskillveda

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Configuration

```bash
# Copy the example env file
copy .env.example .env

# Edit .env with your actual database credentials
# DATABASE_URL=mysql://username:password@host:3306/database_name
```

### Running

```bash
# Step 1: Introspect the database and generate all tools/prompts/templates
python -m src.db.introspect

# Step 2: Start the MCP server
python -m src.main
```

### Testing with MCP Inspector

```bash
npx @modelcontextprotocol/inspector venv\Scripts\python src\main.py
```

This opens a local web UI where you can browse tools, execute them with test parameters, and inspect prompt content.

### Connecting to Claude Desktop

Add this to your Claude Desktop configuration (`%APPDATA%\Claude\claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "zero-knowledge-mcp": {
      "command": "C:\\path\\to\\eskillveda\\venv\\Scripts\\python.exe",
      "args": ["-m", "src.main"],
      "cwd": "C:\\path\\to\\eskillveda",
      "env": {
        "DATABASE_URL": "mysql://user:password@localhost:3306/your_database"
      }
    }
  }
}
```

---

## 12. Design Decisions & Trade-offs

### 12.1 Code Generation vs. Runtime Reflection

**Decision**: Generate static Python files at build time rather than dynamically creating tools at server startup.

**Rationale**: 
- Generated files can be inspected, version-controlled, and debugged.
- No database connection is needed at import time — only at tool execution time.
- The `try/except ImportError` pattern in `main.py` degrades gracefully if generation hasn't run yet.

**Trade-off**: An extra manual step (`python -m src.db.introspect`) is required after schema changes.

### 12.2 Trailing Wildcard Search (`query + '%'`) vs. Leading Wildcard (`'%' + query + '%'`)

**Decision**: Use trailing wildcard only for LIKE searches.

**Rationale**: Leading wildcards (`%query%`) force MySQL to perform a full table scan, ignoring any indexes. Trailing wildcards (`query%`) can leverage B-tree indexes for prefix matching, which scales to large tables.

**Trade-off**: Users cannot search for substrings in the middle of a value. This is acceptable for most use cases (searching by name prefix, city prefix, etc.).

### 12.3 Jinja2 for Code Generation vs. f-strings

**Decision**: Switched from f-strings to Jinja2 templates after encountering production bugs.

**Rationale**: f-string code generation is fragile when the interpolated values contain:
- Spaces or special characters (breaks Python identifiers)
- Python reserved keywords (produces `SyntaxError`)
- Quotes or backslashes (breaks string literals)

Jinja2 cleanly separates the template skeleton from the data, and the `sanitize()` helper ensures all identifiers are valid Python.

### 12.4 One Tool File Per Table vs. Single Monolithic File

**Decision**: Generate a separate `{table}.py` file per table.

**Rationale**: 
- Keeps each file small and focused.
- Makes it easy to see which tables have tools (just list the directory).
- If a single table's generation fails, the others are unaffected.

### 12.5 Structured Error Returns vs. Exception Propagation

**Decision**: `execute_template()` catches all database exceptions and returns `{"success": false, "error": "..."}`.

**Rationale**: Raw exceptions propagated through FastMCP would surface as opaque 500 errors with stack traces. An LLM cannot interpret or recover from a Python traceback. A structured JSON error gives the LLM actionable context (e.g., "Duplicate entry '5' for key 'PRIMARY'") that it can relay to the user in natural language.

---

## 13. Future Improvements

| Area | Improvement |
|---|---|
| **Connection pooling** | Replace per-request `mysql.connector.connect()` with a connection pool for high-throughput scenarios |
| **Schema change detection** | Automatically re-run introspection when `ALTER TABLE` events are detected |
| **Multi-database support** | Extend introspection to support PostgreSQL and SQLite in addition to MySQL |
| **Pagination metadata** | Return total count alongside paginated results so the LLM can offer "page X of Y" |
| **Abbreviation dictionary** | Allow users to provide a custom abbreviation mapping file for domain-specific table naming conventions |
| **Read-only mode** | Add a configuration flag to disable all write tools for production safety |
| **Unit tests** | Add pytest-based tests for the introspection engine, template generation, and execution guard |

---

*This documentation was generated for the Self-Documenting Zero-Knowledge MCP Server project.*
*Last updated: June 2, 2026*
