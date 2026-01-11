from fastmcp import FastMCP
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'expenses.db')
CAT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'categories.json')

mcp = FastMCP("ExpensesTracker")


def init_db():
    with sqlite3.connect(DB_PATH) as c:
        c.execute("""
            CREATE TABLE IF NOT EXISTS expenses(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT DEFAULT '',
                note TEXT DEFAULT ''
            )
        """)


init_db()

@mcp.tool()
def add_expense(date, amount, note, category="", subcategory=""):
    with sqlite3.connect(DB_PATH) as c:
        cur = c.execute(
            "INSERT INTO expenses(date, amount, category, subcategory, note) VALUES (?,?,?,?,?)",
            (date, amount, category, subcategory, note)
        )
        return {
            "status": "ok",
            "id": cur.lastrowid
        }


@mcp.tool()
def list_all_expenses(start_date, end_date):
    with sqlite3.connect(DB_PATH) as c:
        cur = c.execute(
            """
            SELECT id, date, amount, category, subcategory, note
            FROM expenses
            WHERE date BETWEEN ? AND ?
            ORDER BY id ASC
            """,
            (start_date, end_date)
        )

        cols = [d[0] for d in cur.description]
        expenses = [dict(zip(cols, r)) for r in cur.fetchall()]

        return expenses


@mcp.tool()
def summarize(start_date, end_date, category=None):
    with sqlite3.connect(DB_PATH) as c:
        query = (
            """
            SELECT category, SUM(amount) AS total_amount
            FROM expenses
            WHERE date BETWEEN ? AND ?
            """
        )

        params = [start_date, end_date]

        if category:
            query += " AND category = ?"
            params.append(category)

    query += " GROUP BY category ORDER BY category ASC"

    cur = c.execute(query, params)
    cols = [d[0] for d in cur.description]
    summ = [dict(zip(cols, r)) for r in cur.fetchall()]

    return summ


@mcp.resource("expense:///categories", mime_type="application/json")
def get_categories():
    pass

if __name__ == "__main__":
    mcp.run(
        transport="http",
        port="8080",
        host="0.0.0.0",
    )
