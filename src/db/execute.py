import os
from urllib.parse import urlparse
import mysql.connector
from src.db.templates import TEMPLATES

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

def get_connection():
    url = os.getenv("DATABASE_URL")
    config = parse_mysql_url(url)
    return mysql.connector.connect(**config)

def execute_template(template_name: str, params: list = None, role: str = "read", calling_tool: str = "unknown"):
    """
    3. Execution guard
    A single execute_template function is the ONLY path to the database.
    Direct query execution outside this function is architecturally impossible.
    """
    if params is None:
        params = []
        
    # 1. Pre-validated SQL template registry
    template_sql = TEMPLATES.get(template_name)
    if not template_sql:
        raise ValueError(f"Template '{template_name}' not found in registry.")

    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(template_sql, tuple(params))
        
        if role == "write":
            conn.commit()
            return {
                "success": True,
                "affected_rows": cursor.rowcount,
                "insert_id": cursor.lastrowid
            }
        else:
            return cursor.fetchall()
    except Exception as e:
        print(f"[DB ERROR] Error executing template {template_name}: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }
    finally:
        if 'cursor' in locals():
            cursor.close()
        conn.close()
