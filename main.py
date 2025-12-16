import mcp
from fastmcp import FastMCP
import sqlite3
import os
from datetime import datetime
import json

from sortedcontainers.sortedlist import identity

# Portable: Works across Windows, macOS, and Linux without requiring environment variables
DB_PATH = os.path.join(os.path.dirname(__file__), "expenses.db")

# create the mcp app
mcp = FastMCP(name="ExpenseTracker")


# just create the db
def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT DEFAULT '',
                date TEXT NOT NULL,
                note TEXT DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)


# initilise the db
init_db()


# add expense method
@mcp.tool
def add_expense(description: str, amount: float, category: str, subcategory: str = '', note: str = '') -> dict:
    """ Add an expense to the database """
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        now = datetime.now().isoformat()
        cursor.execute("""
        INSERT INTO expenses (description, amount, category, subcategory, date, note, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (description, amount, category, subcategory, datetime.now().strftime('%Y-%m-%d'), note, now, now))
        last_id = cursor.lastrowid
        conn.commit()

    return {"status": "OK", "id": last_id}


# list all the expenses
@mcp.tool
def list_expenses():
    """ List all expenses """
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
        SELECT description, amount, category, subcategory, date, note, created_at, updated_at from expenses
        ORDER BY created_at DESC
        """)
        columns = []
        for d in cursor.description:
            columns.append(d[0])

        return [dict(zip(columns, row)) for row in cursor.fetchall()]


@mcp.resource("info://server")
def server_info() -> str:
    """ Return server information """
    info = {
        "name": "Expense Tracker",
        "version": "1.0",
        "description": "A basic MCP server from tracking expenses",
        "author": "Rohit P",

    }
    return json.dumps(info)

# this is for local mcp server
# if __name__ == "__main__":
#     mcp.run()


# for remote server
if __name__ == "__main__":
    mcp.run(transport="http",host="localhost",port=8080)
