import mcp
from fastmcp import FastMCP
import aiosqlite
import os
from datetime import datetime
import json
import asyncio

# Portable: Works across Windows, macOS, and Linux without requiring environment variables
DB_PATH = os.path.join(os.path.dirname(__file__), "expenses.db")

# create the mcp app
mcp = FastMCP(name="ExpenseTracker")


# just create the db
async def init_db():
    try:
        async with aiosqlite.connect(DB_PATH) as conn:
            await conn.execute("""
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
            await conn.commit()
    except aiosqlite.Error as e:
        print(f"Error initializing database: {e}")
        raise


# initilise the db
asyncio.run(init_db())


# add expense method
@mcp.tool
async def add_expense(description: str, amount: float, category: str, subcategory: str = '', note: str = '') -> dict:
    """ Add an expense to the database """
    try:
        async with aiosqlite.connect(DB_PATH) as conn:
            now = datetime.now().isoformat()
            cursor = await conn.execute("""
            INSERT INTO expenses (description, amount, category, subcategory, date, note, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (description, amount, category, subcategory, datetime.now().strftime('%Y-%m-%d'), note, now, now))
            last_id = cursor.lastrowid
            await conn.commit()
            return {"status": "OK", "id": last_id}
    except aiosqlite.Error as e:
        return {"status": "ERROR", "message": f"Database error: {str(e)}"}
    except Exception as e:
        return {"status": "ERROR", "message": f"Unexpected error: {str(e)}"}


# list all the expenses
@mcp.tool
async def list_expenses():
    """ List all expenses """
    try:
        async with aiosqlite.connect(DB_PATH) as conn:
            conn.row_factory = aiosqlite.Row
            async with conn.execute("""
            SELECT description, amount, category, subcategory, date, note, created_at, updated_at from expenses
            ORDER BY created_at DESC
            """) as cursor:
                rows = await cursor.fetchall()
                if rows:
                    columns = [description[0] for description in cursor.description]
                    return [dict(zip(columns, row)) for row in rows]
                else:
                    return []
    except aiosqlite.Error as e:
        return {"status": "ERROR", "message": f"Database error: {str(e)}"}
    except Exception as e:
        return {"status": "ERROR", "message": f"Unexpected error: {str(e)}"}


@mcp.resource("info://server")
async def server_info() -> str:
    """ Return server information """
    try:
        info = {
            "name": "Expense Tracker",
            "version": "1.0",
            "description": "A basic MCP server for tracking expenses",
            "author": "Rohit P",
        }
        return json.dumps(info)
    except Exception as e:
        return json.dumps({"error": f"Failed to get server info: {str(e)}"})

# this is for local mcp server
# if __name__ == "__main__":
#     mcp.run()


# for remote server
if __name__ == "__main__":
    mcp.run(transport="http",host="localhost",port=8080)
