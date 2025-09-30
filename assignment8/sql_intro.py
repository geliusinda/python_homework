from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).parent / ".." / "db" / "magazines.db"

def connect_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = 1")
    return conn

def create_tables(conn):
    try:
        cur = conn.cursor()
        cur.execute("""
        CREATE TABLE IF NOT EXISTS publishers (
            publisher_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE
        );
        """)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS magazines (
            magazine_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            publisher_id INTEGER NOT NULL,
            FOREIGN KEY (publisher_id) REFERENCES publishers(publisher_id) ON DELETE CASCADE ON UPDATE CASCADE
        );
        """)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS subscribers (
            subscriber_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            address TEXT NOT NULL,
            UNIQUE (name, address)
        );
        """)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS subscriptions (
            subscription_id INTEGER PRIMARY KEY,
            subscriber_id INTEGER NOT NULL,
            magazine_id INTEGER NOT NULL,
            expiration_date TEXT NOT NULL,
            FOREIGN KEY (subscriber_id) REFERENCES subscribers(subscriber_id) ON DELETE CASCADE ON UPDATE CASCADE,
            FOREIGN KEY (magazine_id) REFERENCES magazines(magazine_id) ON DELETE CASCADE ON UPDATE CASCADE,
            UNIQUE (subscriber_id, magazine_id)
        );
        """)
        conn.commit()
        print("Tables created.")
    except Exception as e:
        print("Error creating tables:", e)

def add_publisher(conn, name):
    try:
        cur = conn.cursor()
        cur.execute("INSERT OR IGNORE INTO publishers(name) VALUES (?)", (name,))
        conn.commit()
        cur.execute("SELECT publisher_id FROM publishers WHERE name = ?", (name,))
        return cur.fetchone()[0]
    except Exception as e:
        print("Error in add_publisher:", e)

def add_magazine(conn, name, publisher_name):
    try:
        pub_id = add_publisher(conn, publisher_name)
        cur = conn.cursor()
        cur.execute("INSERT OR IGNORE INTO magazines(name, publisher_id) VALUES (?, ?)", (name, pub_id))
        conn.commit()
        cur.execute("SELECT magazine_id FROM magazines WHERE name = ?", (name,))
        return cur.fetchone()[0]
    except Exception as e:
        print("Error in add_magazine:", e)

def add_subscriber(conn, name, address):
    try:
        cur = conn.cursor()
        cur.execute("INSERT OR IGNORE INTO subscribers(name, address) VALUES (?, ?)", (name, address))
        conn.commit()
        cur.execute("SELECT subscriber_id FROM subscribers WHERE name = ? AND address = ?", (name, address))
        return cur.fetchone()[0]
    except Exception as e:
        print("Error in add_subscriber:", e)

def add_subscription(conn, subscriber_name, subscriber_address, magazine_name, expiration_date):
    try:
        cur = conn.cursor()
        cur.execute("SELECT subscriber_id FROM subscribers WHERE name = ? AND address = ?", (subscriber_name, subscriber_address))
        row = cur.fetchone()
        sub_id = row[0] if row else add_subscriber(conn, subscriber_name, subscriber_address)
        cur.execute("SELECT magazine_id FROM magazines WHERE name = ?", (magazine_name,))
        mrow = cur.fetchone()
        if mrow is None:
            raise ValueError(f"Magazine '{magazine_name}' not found.")
        mag_id = mrow[0]
        cur.execute("INSERT OR IGNORE INTO subscriptions(subscriber_id, magazine_id, expiration_date) VALUES (?, ?, ?)", (sub_id, mag_id, expiration_date))
        conn.commit()
        print(f"Subscription added: {subscriber_name} -> {magazine_name} (expires {expiration_date})")
    except Exception as e:
        print("Error in add_subscription:", e)

def query_all_subscribers(conn):
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM subscribers;")
        rows = cur.fetchall()
        print("\nSubscribers:")
        for r in rows:
            print(f"  {r[0]} | {r[1]} | {r[2]}")
    except Exception as e:
        print("Error in query_all_subscribers:", e)

def query_all_magazines_sorted(conn):
    try:
        cur = conn.cursor()
        cur.execute("SELECT m.magazine_id, m.name, p.name FROM magazines m JOIN publishers p ON m.publisher_id = p.publisher_id ORDER BY m.name;")
        rows = cur.fetchall()
        print("\nMagazines:")
        for r in rows:
            print(f"  {r[0]} | {r[1]} | publisher: {r[2]}")
    except Exception as e:
        print("Error in query_all_magazines_sorted:", e)

def query_magazines_by_publisher(conn, publisher_name):
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT m.magazine_id, m.name, p.name
            FROM magazines m
            JOIN publishers p ON m.publisher_id = p.publisher_id
            WHERE p.name = ?
            ORDER BY m.name;
        """, (publisher_name,))
        rows = cur.fetchall()
        print(f"\nMagazines from {publisher_name}:")
        if not rows:
            print("  none")
        for r in rows:
            print(f"  {r[0]} | {r[1]}")
    except Exception as e:
        print("Error in query_magazines_by_publisher:", e)

def seed(conn):
    add_magazine(conn, "Nature World", "Green Leaf Publishing")
    add_magazine(conn, "Tech Monthly", "ByteWorks")
    add_magazine(conn, "Foodie Fun", "Tasty Pages")
    add_magazine(conn, "AI Digest", "ByteWorks")
    add_magazine(conn, "Gourmet Today", "Tasty Pages")
    add_magazine(conn, "Eco Living", "Green Leaf Publishing")
    add_subscriber(conn, "Alice Johnson", "123 Maple St")
    add_subscriber(conn, "Bob Smith", "456 Oak Ave")
    add_subscriber(conn, "Charlie Kim", "789 Pine Rd")
    add_subscriber(conn, "Alice Johnson", "123 Maple St")
    add_subscription(conn, "Alice Johnson", "123 Maple St", "Tech Monthly", "2026-06-30")
    add_subscription(conn, "Alice Johnson", "123 Maple St", "AI Digest", "2026-12-31")
    add_subscription(conn, "Bob Smith", "456 Oak Ave", "Foodie Fun", "2026-03-15")
    add_subscription(conn, "Charlie Kim", "789 Pine Rd", "Nature World", "2026-10-01")
    add_subscription(conn, "Alice Johnson", "123 Maple St", "AI Digest", "2026-12-31")

def main():
    conn = None
    try:
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        conn = connect_db()
        print(f"DB: {DB_PATH.resolve()}")
        create_tables(conn)
        seed(conn)
        query_all_subscribers(conn)
        query_all_magazines_sorted(conn)
        query_magazines_by_publisher(conn, "ByteWorks")
    except Exception as e:
        print("Unexpected error:", e)
    finally:
        if conn:
            try:
                conn.close()
                print("\nConnection closed.")
            except Exception as e:
                print("Error closing connection:", e)

if __name__ == "__main__":
    main()
