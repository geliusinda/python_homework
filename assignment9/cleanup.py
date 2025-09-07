from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).resolve().parents[1] / "db" / "lesson.db"

conn = sqlite3.connect(DB_PATH)
try:
    conn.execute("PRAGMA foreign_keys = 1")
    conn.execute("DELETE FROM line_items WHERE order_id = 250")
    conn.execute("DELETE FROM orders WHERE order_id = 250")
    conn.commit()
    cur1 = conn.execute("SELECT COUNT(*) FROM orders WHERE order_id = 250").fetchone()[0]
    cur2 = conn.execute("SELECT COUNT(*) FROM line_items WHERE order_id = 250").fetchone()[0]
    print(f"orders left: {cur1}, line_items left: {cur2}")
finally:
    conn.close()
