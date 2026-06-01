# import mysql.connector
import os

# conn = mysql.connector.connect(
#     host="localhost",
#     user="mcp_user",
#     password="McpPassword123",
#     database="legacy_db"
# )

# print("Connected!")
# conn.close()
print(os.getenv("DATABASE_URL"))