import sqlite3

DB_PATH = r"c:/Users/Admin/Downloads/ERGID_beta/ergid.db"

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn
