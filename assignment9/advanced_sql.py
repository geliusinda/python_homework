from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).resolve().parents[1] / "db" / "lesson.db"

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = 1")
    return conn

def task1(conn):
    sql = """
        SELECT o.order_id, SUM(p.price * li.quantity) AS total_price
        FROM orders o
        JOIN line_items li ON li.order_id = o.order_id
        JOIN products p ON p.product_id = li.product_id
        GROUP BY o.order_id
        ORDER BY o.order_id
        LIMIT 5
    """
    for r in conn.execute(sql):
        print(f"[T1] order_id={r['order_id']} total_price={r['total_price']:.2f}")

def task2(conn):
    sql = """
        SELECT c.customer_name, AVG(oq.total_price) AS average_total_price
        FROM customers c
        LEFT JOIN (
            SELECT o.customer_id AS customer_id_b,
                   SUM(p.price * li.quantity) AS total_price
            FROM orders o
            JOIN line_items li ON li.order_id = o.order_id
            JOIN products p ON p.product_id = li.product_id
            GROUP BY o.order_id
        ) oq ON c.customer_id = oq.customer_id_b
        GROUP BY c.customer_id
        ORDER BY c.customer_name
    """
    for r in conn.execute(sql):
        avg_val = r["average_total_price"]
        avg_str = f"{avg_val:.2f}" if avg_val is not None else "NULL"
        print(f"[T2] {r['customer_name']}: average_total_price={avg_str}")


def task3(conn):
    # ids
    cust = conn.execute(
        "SELECT customer_id FROM customers WHERE customer_name = ?",
        ("Perez and Sons",),
    ).fetchone()
    emp = conn.execute(
        "SELECT employee_id FROM employees WHERE first_name = ? AND last_name = ?",
        ("Miranda", "Harris"),
    ).fetchone()
    prods = conn.execute(
        "SELECT product_id FROM products ORDER BY price ASC, product_id ASC LIMIT 5"
    ).fetchall()
    if not cust or not emp or len(prods) < 5:
        raise RuntimeError("Проверь наличие клиента, сотрудника и ≥5 товаров")

    # транзакция: заказ + позиции
    try:
        conn.execute("BEGIN")
        cur = conn.execute(
            "INSERT INTO orders (customer_id, employee_id) VALUES (?, ?)",
            (cust["customer_id"], emp["employee_id"]),
        )
        order_id = cur.lastrowid
        for pr in prods:
            conn.execute(
                "INSERT INTO line_items (order_id, product_id, quantity) VALUES (?, ?, ?)",
                (order_id, pr["product_id"], 10),
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise

    # печать списка позиций с названиями товаров (устойчиво к name/product_name)
    sql_try = """
        SELECT li.line_item_id, li.quantity, p.name AS product_name
        FROM line_items li
        JOIN products p ON p.product_id = li.product_id
        WHERE li.order_id = ?
        ORDER BY li.line_item_id
    """
    try:
        rows = conn.execute(sql_try, (order_id,)).fetchall()
    except sqlite3.OperationalError:
        sql_fallback = """
            SELECT li.line_item_id, li.quantity, p.product_name AS product_name
            FROM line_items li
            JOIN products p ON p.product_id = li.product_id
            WHERE li.order_id = ?
            ORDER BY li.line_item_id
        """
        rows = conn.execute(sql_fallback, (order_id,)).fetchall()

    for r in rows:
        print(f"[T3] order_id={order_id} line_item_id={r['line_item_id']} qty={r['quantity']} product={r['product_name']}")


def task4(conn):
    sql = """
        SELECT e.employee_id, e.first_name, e.last_name, COUNT(o.order_id) AS order_count
        FROM employees e
        JOIN orders o ON o.employee_id = e.employee_id
        GROUP BY e.employee_id
        HAVING COUNT(o.order_id) > 5
        ORDER BY order_count DESC, e.last_name, e.first_name
    """
    for r in conn.execute(sql):
        print(f"[T4] {r['employee_id']} {r['first_name']} {r['last_name']} orders={r['order_count']}")

def main():
    if not DB_PATH.exists():
        raise SystemExit(f"DB not found: {DB_PATH}")
    conn = connect()
    try:
        task1(conn)
        task2(conn)
        task3(conn)
        task4(conn)
    finally:
        conn.close()

if __name__ == "__main__":
    main()
