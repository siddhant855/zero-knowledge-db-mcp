import os
import json
import logging
import mysql.connector
from urllib.parse import urlparse
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def parse_mysql_url(url: str):
    if not url:
        return {}
    parsed = urlparse(url)
    return {
        "host": parsed.hostname,
        "port": parsed.port or 3306,
        "user": parsed.username,
        "password": parsed.password,
        "database": parsed.path.lstrip('/')
    }

def mysql_type_to_python(mysql_type: str) -> str:
    t = mysql_type.lower()
    if t in ['int', 'integer', 'bigint', 'smallint', 'tinyint', 'mediumint']:
        return 'int'
    if t in ['decimal', 'numeric', 'float', 'double']:
        return 'float'
    if t in ['boolean', 'bit']:
        return 'bool'
    if t == 'json':
        return 'dict'
    return 'str'

def normalize_table_name(name: str) -> str:
    norm = name.lower()
    for prefix in ['tbl_', 't_', 'mst_', 'ref_', 'lkp_']:
        if norm.startswith(prefix):
            norm = norm[len(prefix):]
    for suffix in ['_mst', '_hdr', '_dtl', '_ref', '_hist', '_lkp']:
        if norm.endswith(suffix):
            norm = norm[:-len(suffix)]
    return norm

def expand_abbreviations(name: str) -> str:
    aliases = {
        'cust': 'customer',
        'usr': 'user',
        'prod': 'product',
        'ord': 'order',
        'inv': 'invoice',
        'supp': 'supplier'
    }
    parts = name.split('_')
    return '_'.join([aliases.get(p, p) for p in parts])

def get_base_name(table_name: str) -> str:
    norm = normalize_table_name(table_name)
    return expand_abbreviations(norm)
def introspect():
    logger.info("Starting autonomous database introspection (MySQL + Python)...")
    
    config = parse_mysql_url(os.getenv("DATABASE_URL"))
    conn = mysql.connector.connect(**config)
    cursor = conn.cursor(dictionary=True)
    
    schema_map = {}
    
    cursor.execute("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = DATABASE() AND table_type = 'BASE TABLE'
    """)
    rows = cursor.fetchall()
    print(rows)

    tables = [
    r.get("table_name") or r.get("TABLE_NAME")
    for r in rows
        ]
    logger.info(f"Found tables: {', '.join(tables)}")
    
    for table in tables:
        cursor.execute("""
            SELECT column_name, data_type, is_nullable, column_default
            FROM information_schema.columns
            WHERE table_name = %s AND table_schema = DATABASE()
        """, (table,))
        columns = [{
            "column_name": c.get("column_name", c.get("COLUMN_NAME")),
            "data_type": c.get("data_type", c.get("DATA_TYPE")),
            "is_nullable": c.get("is_nullable", c.get("IS_NULLABLE")),
        } for c in cursor.fetchall()]
        
        cursor.execute("""
            SELECT
                tc.CONSTRAINT_TYPE as constraint_type,
                kcu.COLUMN_NAME as column_name,
                kcu.REFERENCED_TABLE_NAME as foreign_table_name,
                kcu.REFERENCED_COLUMN_NAME as foreign_column_name
            FROM information_schema.TABLE_CONSTRAINTS tc
            JOIN information_schema.KEY_COLUMN_USAGE kcu
                ON tc.CONSTRAINT_NAME = kcu.CONSTRAINT_NAME
                AND tc.TABLE_SCHEMA = kcu.TABLE_SCHEMA
            WHERE tc.TABLE_SCHEMA = DATABASE() AND tc.TABLE_NAME = %s
        """, (table,))
        constraints = cursor.fetchall()
        
        cursor.execute("""
            SELECT table_rows AS estimate
            FROM information_schema.tables
            WHERE table_schema = DATABASE() AND table_name = %s
        """, (table,))
        row_estimate = cursor.fetchone()
        row_estimate = row_estimate.get('estimate') if row_estimate else 0
        
        schema_map[table] = {
            "columns": columns,
            "constraints": constraints,
            "rowEstimate": row_estimate or 0,
            "inferredRelations": []
        }

    # Pre-compute base names
    base_names = {t: get_base_name(t) for t in tables}

    # Infer relationships
    for table in tables:
        cols = schema_map[table]["columns"]
        for col in cols:
            col_name = col["column_name"]
            if col_name.endswith('_id'):
                potential_entity = col_name[:-3]
                expanded_potential = expand_abbreviations(potential_entity)
                
                best_match = None
                best_confidence = 0.0
                
                for target_table in tables:
                    if target_table == table:
                        continue
                        
                    target_base = base_names[target_table]
                    confidence = 0.0
                    
                    # Exact raw match
                    if target_table == potential_entity or target_table == potential_entity + 's':
                        confidence = 0.95
                    # Expanded base match
                    elif target_base == expanded_potential or target_base + 's' == expanded_potential:
                        confidence = 0.85
                    # Partial base match
                    elif target_base.startswith(expanded_potential) or expanded_potential.startswith(target_base):
                        confidence = 0.60
                        
                    if confidence > best_confidence:
                        best_confidence = confidence
                        best_match = target_table
                
                if best_match and best_confidence >= 0.60:
                    exists = any(c.get('column_name') == col_name and c.get('constraint_type') == 'FOREIGN KEY' for c in schema_map[table]["constraints"])
                    if not exists:
                        schema_map[table]["inferredRelations"].append({
                            "column": col_name,
                            "targetTable": best_match,
                            "targetColumn": "id",
                            "confidence": best_confidence
                        })

    cursor.close()
    conn.close()

    generate_templates(schema_map)
    generate_tools(schema_map)
    generate_prompts(schema_map)
    
    logger.info("Introspection and auto-generation completed.")

def generate_templates(schema_map):
    templates_content = "# Auto-generated by introspect.py\n# Do not edit manually. All templates are hardcoded at server startup.\n\nTEMPLATES = {\n"
    
    for table, data in schema_map.items():
        columns = [c["column_name"] for c in data["columns"]]
        pk = next((c.get("column_name") for c in data["constraints"] if c.get("constraint_type") == 'PRIMARY KEY'), 'id')
        
        templates_content += f"    '{table}_list': 'SELECT * FROM `{table}` LIMIT %s OFFSET %s',\n"
        templates_content += f"    '{table}_get_by_id': 'SELECT * FROM `{table}` WHERE `{pk}` = %s',\n"
        
        placeholders = ", ".join(["%s"] * len(columns))
        col_list = "`, `".join(columns)
        templates_content += f"    '{table}_create': 'INSERT INTO `{table}` (`{col_list}`) VALUES ({placeholders})',\n"
        
        set_clause = ", ".join([f"`{c}` = %s" for c in columns])
        templates_content += f"    '{table}_update': 'UPDATE `{table}` SET {set_clause} WHERE `{pk}` = %s',\n"
        templates_content += f"    '{table}_delete': 'DELETE FROM `{table}` WHERE `{pk}` = %s',\n"
        
        string_cols = [c for c in data["columns"] if c["data_type"].lower() in ['varchar', 'char', 'text', 'longtext', 'mediumtext']]
        if string_cols:
            search_clause = " OR ".join([f"`{c['column_name']}` LIKE %s" for c in string_cols])
            templates_content += f"    '{table}_search': 'SELECT * FROM `{table}` WHERE {search_clause}',\n"
            
    templates_content += "}\n"
    
    with open(os.path.join(os.path.dirname(__file__), 'templates.py'), 'w') as f:
        f.write(templates_content)

def generate_tools(schema_map):
    import re
    import keyword
    from jinja2 import Template

    tools_dir = os.path.join(os.path.dirname(__file__), '..', 'tools')
    os.makedirs(tools_dir, exist_ok=True)
    
    template_str = """from src.db.execute import execute_template
from mcp.server.fastmcp import FastMCP
from typing import Optional, Any
import json

def register_tools(mcp: FastMCP):
    @mcp.tool()
    def list_{{ table }}(limit: int = 50, offset: int = 0) -> str:
        \"\"\"Retrieve a paginated list of rows from the {{ table }} table.\"\"\"
        res = execute_template('{{ table }}_list', [limit, offset], "read", "list_{{ table }}")
        return json.dumps(res, default=str, indent=2)

    @mcp.tool()
    def get_{{ table }}_by_id(id: str) -> str:
        \"\"\"Retrieve a single row from the {{ table }} table by its primary key.\"\"\"
        res = execute_template('{{ table }}_get_by_id', [id], "read", "get_{{ table }}_by_id")
        return json.dumps(res[0] if res else None, default=str, indent=2)

    @mcp.tool()
    def create_{{ table }}({{ create_args }}) -> str:
        \"\"\"Insert a new row into the {{ table }} table.\"\"\"
        params = [{{ params_list }}]
        res = execute_template('{{ table }}_create', params, "write", "create_{{ table }}")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def update_{{ table }}({{ update_args }}) -> str:
        \"\"\"Update an existing row in the {{ table }} table.\"\"\"
        params = [{{ params_list }}, target_{{ pk_param }}]
        res = execute_template('{{ table }}_update', params, "write", "update_{{ table }}")
        return json.dumps(res, indent=2)

    @mcp.tool()
    def delete_{{ table }}(id: str) -> str:
        \"\"\"Delete a row from the {{ table }} table.\"\"\"
        res = execute_template('{{ table }}_delete', [id], "write", "delete_{{ table }}")
        return json.dumps(res, indent=2)
{% if has_search %}
    @mcp.tool()
    def search_{{ table }}(query: str) -> str:
        \"\"\"Search across string columns in the {{ table }} table.\"\"\"
        res = execute_template('{{ table }}_search', [{{ search_params }}], "read", "search_{{ table }}")
        return json.dumps(res, default=str, indent=2)
{% endif %}
"""
    jinja_template = Template(template_str)

    def sanitize(name):
        s = re.sub(r'\W|^(?=\d)', '_', name)
        if keyword.iskeyword(s):
            s += '_'
        return s

    init_content = "from mcp.server.fastmcp import FastMCP\n"
    init_content += "def register_all_tools(mcp: FastMCP):\n"
    init_content += "    pass\n"
    
    for table, data in schema_map.items():
        columns = data["columns"]
        pk = next((c.get("column_name") for c in data["constraints"] if c.get("constraint_type") == 'PRIMARY KEY'), 'id')
        pk_safe = sanitize(pk)
        
        create_args_mandatory = []
        create_args_optional = []
        params_list_arr = []
        for c in columns:
            ptype = mysql_type_to_python(c['data_type'])
            safe_name = sanitize(c['column_name'])
            params_list_arr.append(safe_name)
            if c['is_nullable'] == 'YES':
                create_args_optional.append(f"{safe_name}: Optional[{ptype}] = None")
            else:
                create_args_mandatory.append(f"{safe_name}: {ptype}")
                
        create_args = create_args_mandatory + create_args_optional
        create_args_str = ", ".join(create_args)
        params_list_str = ", ".join(params_list_arr)
        update_args_str = f"target_{pk_safe}: str"
        if create_args_str:
            update_args_str += ", " + create_args_str
        
        string_cols = [c for c in columns if c["data_type"].lower() in ['varchar', 'char', 'text', 'longtext', 'mediumtext']]
        has_search = len(string_cols) > 0
        search_params = ", ".join(["query+'%'"] * len(string_cols))
        
        file_content = jinja_template.render(
            table=table,
            pk_param=pk_safe,
            create_args=create_args_str,
            update_args=update_args_str,
            params_list=params_list_str,
            has_search=has_search,
            search_params=search_params
        )
        
        with open(os.path.join(tools_dir, f'{table}.py'), 'w') as f:
            f.write(file_content)
            
        init_content += f"    from . import {table}\n"
        init_content += f"    {table}.register_tools(mcp)\n"

    with open(os.path.join(tools_dir, '__init__.py'), 'w') as f:
        f.write(init_content)


def generate_prompts(schema_map):
    prompts_dir = os.path.join(os.path.dirname(__file__), '..', 'prompts')
    os.makedirs(prompts_dir, exist_ok=True)
    
    init_content = "from mcp.server.fastmcp import FastMCP\n"
    init_content += "def register_all_prompts(mcp: FastMCP):\n"
    init_content += "    pass\n"
    
    joins_content = "from mcp.server.fastmcp import FastMCP\nfrom mcp.types import PromptMessage, TextContent\n\n"
    joins_content += "def register_joins(mcp: FastMCP):\n"
    joins_content += "    pass\n"
    
    for table, data in schema_map.items():
        all_relations = []
        for c in data["constraints"]:
            if c.get("constraint_type") == 'FOREIGN KEY':
                c_copy = c.copy()
                c_copy["confidence"] = 1.0  # Explicit FKs have 100% confidence
                all_relations.append(c_copy)
        all_relations.extend(data.get("inferredRelations", []))
        
        for rel in all_relations:
            fk_col = rel.get("column_name") or rel.get("column")
            target_table = rel.get("foreign_table_name") or rel.get("targetTable")
            target_col = rel.get("foreign_column_name") or rel.get("targetColumn")
            confidence = rel.get("confidence", 0.0)
            
            joins_content += f'''
    @mcp.prompt(name="join_{table}_{target_table}", description="Explain the relationship between {table} and {target_table}")
    def prompt_join_{table}_{target_table}() -> list[PromptMessage]:
        return [
            PromptMessage(
                role="user",
                content=TextContent(
                    type="text",
                    text="""Relationship: {table} connects to {target_table} via {table}.{fk_col} = {target_table}.{target_col}.
Confidence Score: {confidence:.2f}

This join retrieves related data spanning these entities.

Canonical SQL Example:
SELECT * FROM `{table}`
JOIN `{target_table}` ON `{table}`.`{fk_col}` = `{target_table}`.`{target_col}`;

Use Case: Use this relationship when answering user queries that require data from both the {table} domain and the {target_table} domain."""
                )
            )
        ]
'''
    with open(os.path.join(prompts_dir, 'joins.py'), 'w') as f:
        f.write(joins_content)
        
    overview_text = "Domain Model Overview:\\n"
    for table, data in schema_map.items():
        overview_text += f"- {table}: Stores {table} records. (~{data['rowEstimate']} rows)\\n"
        
    overview_content = "from mcp.server.fastmcp import FastMCP\nfrom mcp.types import PromptMessage, TextContent\n\n"
    overview_content += "def register_overview(mcp: FastMCP):\n"
    overview_content += f'''
    @mcp.prompt(name="schema_overview", description="Master schema overview")
    def prompt_schema_overview() -> list[PromptMessage]:
        return [
            PromptMessage(
                role="user",
                content=TextContent(
                    type="text",
                    text="""{overview_text}"""
                )
            )
        ]
'''
    with open(os.path.join(prompts_dir, 'overview.py'), 'w') as f:
        f.write(overview_content)
        
    init_content += "    from . import joins\n"
    init_content += "    joins.register_joins(mcp)\n"
    init_content += "    from . import overview\n"
    init_content += "    overview.register_overview(mcp)\n"

    with open(os.path.join(prompts_dir, '__init__.py'), 'w') as f:
        f.write(init_content)

if __name__ == "__main__":
    introspect()
