import sqlite3

MAX_ROWS = 50
DB_PATH = "db/customers.db"

# connect to db
conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)


def get_db_schema():
    cursor = conn.execute("SELECT sql from sqlite_master WHERE type='table'")
    rows = cursor.fetchall()

    statements = [row[0] for row in rows]
    return statements


def is_safe_select(query):
    q = query.strip().rstrip(";").lower()
    return q.startswith("select")


def run_sql(query):
    if not is_safe_select(query):
        return {"error": "Unsafe query, only a select statement is allowed!"}

    try:
        cursor = conn.execute(query)
        rows = cursor.fetchmany(MAX_ROWS + 1)
    except sqlite3.Error as err:
        return f"Error: {err}"

    cols = [col[0] for col in cursor.description]
    is_truncated = len(rows) > MAX_ROWS

    return {"rows": rows[:MAX_ROWS], "columns": cols, "is_truncated": is_truncated}
